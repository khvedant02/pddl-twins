#!/usr/bin/env python3
"""Replay the witness plan of every task in tasks/ and check it against the task's certificate.

For each task directory (domain.pddl, problem.pddl, witness.plan, certificate.json) this script
  1. checks the SHA-256 hashes of the three files recorded in the certificate,
  2. replays the plan step by step on the STRIPS task (preconditions, then deletes, then adds),
  3. checks that the final state satisfies the goal, and
  4. checks that the plan length equals the certified lower and upper bound.

Only the Python standard library is used. Usage: python3 check/replay.py [tasks_dir]
"""
import hashlib
import json
import sys
from pathlib import Path


def tokens(text):
    text = "\n".join(line.split(";", 1)[0] for line in text.splitlines())
    return text.replace("(", " ( ").replace(")", " ) ").lower().split()


def parse(text):
    stack, out = [[]], None
    for tok in tokens(text):
        if tok == "(":
            stack.append([])
        elif tok == ")":
            done = stack.pop()
            stack[-1].append(done)
        else:
            stack[-1].append(tok)
    if len(stack) != 1 or len(stack[0]) != 1:
        raise ValueError("unbalanced parentheses")
    return stack[0][0]


def conjuncts(expr):
    if not expr:
        return []
    if expr[0] == "and":
        return [c for e in expr[1:] for c in conjuncts(e)]
    return [expr]


def literal(expr):
    """Return (positive, atom) for a ground literal; equality atoms are kept as ('=', a, b)."""
    if expr[0] == "not":
        return False, tuple(expr[1])
    return True, tuple(expr)


def holds(lit, state):
    positive, atom = lit
    value = (atom[1] == atom[2]) if atom[0] == "=" else (atom in state)
    return value == positive


def load_task(folder):
    domain, problem = parse((folder / "domain.pddl").read_text()), parse((folder / "problem.pddl").read_text())
    actions = {}
    for item in domain[2:]:
        if isinstance(item, list) and item and item[0] == ":action":
            name, fields = item[1], dict(zip(item[2::2], item[3::2]))
            if fields.get(":parameters"):
                raise ValueError(f"{folder.name}: action {name} has parameters; only ground tasks are supported")
            pre = [literal(c) for c in conjuncts(fields.get(":precondition", []))]
            eff = [literal(c) for c in conjuncts(fields.get(":effect", []))]
            actions[name] = (pre, {a for p, a in eff if p}, {a for p, a in eff if not p})
    sections = {item[0]: item[1:] for item in problem[2:] if isinstance(item, list)}
    init = {tuple(a) for a in sections[":init"]}
    goal = [literal(c) for c in conjuncts(sections[":goal"][0])]
    return actions, init, goal


def check_task(folder):
    cert = json.loads((folder / "certificate.json").read_text())
    for name, key in (("domain.pddl", "domain_sha256"), ("problem.pddl", "problem_sha256"),
                      ("witness.plan", "witness_sha256")):
        if hashlib.sha256((folder / name).read_bytes()).hexdigest() != cert[key]:
            return f"hash of {name} differs from certificate"
    actions, state, goal = load_task(folder)
    plan = [line.strip()[1:-1].strip().lower() for line in (folder / "witness.plan").read_text().splitlines()
            if line.strip().startswith("(")]
    for step, name in enumerate(plan, 1):
        if name not in actions:
            return f"step {step}: unknown action {name}"
        pre, add, delete = actions[name]
        if not all(holds(lit, state) for lit in pre):
            return f"step {step}: precondition of {name} fails"
        state = (state - delete) | add
    if not all(holds(lit, state) for lit in goal):
        return "plan does not reach the goal"
    if not len(plan) == cert["lower_bound"] == cert["upper_bound"]:
        return f"plan length {len(plan)} differs from certified bounds {cert['lower_bound']}..{cert['upper_bound']}"
    return None


def main():
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1] / "tasks"
    folders = sorted(p for p in root.iterdir() if (p / "certificate.json").exists())
    failures = [(f.name, msg) for f in folders if (msg := check_task(f))]
    for name, msg in failures:
        print(f"FAIL {name}: {msg}")
    print(f"{len(folders) - len(failures)} of {len(folders)} tasks: witness plan valid, reaches the goal, "
          f"and its length equals the certified optimal length")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
