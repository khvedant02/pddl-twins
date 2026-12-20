#!/usr/bin/env python3
"""Recompute the paper's coverage counts and paired tests from the run records in results/.

Only the Python standard library is used. Usage: python3 check/tables.py
Sections:
  1. Main campaign, 96 matched groups (seeds 1-4), 10 s: coverage of hard tasks and both controls for
     every configuration, and the 22 exact McNemar tests (hard vs. control) with Holm adjustment.
  2. Coverage by seed.
  3. Follow-up studies (replication, 300 s, 300 s with SSS, reordering, effect-matched controls,
     Madagascar): coverage per arm and configuration.
"""
import csv
import json
from collections import Counter, defaultdict
from math import comb
from pathlib import Path

R = Path(__file__).resolve().parents[1] / "results"
MAIN = ("lama_first", "lazy_gbfs_ff", "astar_lmcut", "astar_lmcut_sss")


def exact(a, b):
    """Two-sided exact McNemar (conditional binomial) p-value for discordant counts a and b."""
    return min(1.0, sum(comb(a + b, j) for j in range(min(a, b) + 1)) * 2 / (1 << (a + b)))


def holm(p):
    out, prev = {}, 0.0
    for i, key in enumerate(sorted(p, key=p.get)):
        prev = min(1.0, max(prev, p[key] * (len(p) - i)))
        out[key] = prev
    return out


def ptext(p):
    return "<.001" if p < 0.001 else f"{p:.3f}"


def campaign():
    runs = [json.loads(l) for l in (R / "campaign/runs.jsonl").open()]
    attempts = [r for r in runs if r["type"] == "run"]
    verdicts = {r["key"]: r["verdict"] for r in runs if r["type"] == "validation"}
    assert all(verdicts.get(r["key"]) == "native_replayed" for r in attempts if r["status"] == "solved"), \
        "a solved run lacks a native replay"
    first = [r for r in attempts if r["total_cpu_limit"] == 10]
    solved = {(r["task_uid"], r["config"]) for r in first if r["within_limit"]}
    configs = sorted({r["config"] for r in first})
    groups = defaultdict(dict)
    for t in json.loads((R / "campaign/sets/hardness.tasks.json").read_text()):
        groups[t["pair_id"]][t["control_kind"] or "hard"] = t
    assert len(groups) == 96 and all(len(g) == 3 for g in groups.values()), "incomplete matched groups"

    print("1. Main campaign, 96 matched groups, 10 s CPU, 4 GiB")
    print(f"{'configuration':18s} {'hard':>5s} {'compat':>7s} {'decoup':>7s}")
    for cfg in configs:
        c = {v: sum((g[v]["uid"], cfg) in solved for g in groups.values()) for v in ("hard", "compatible", "decoupled")}
        print(f"{cfg:18s} {c['hard']:5d} {c['compatible']:7d} {c['decoupled']:7d}")
    probs, counts = {}, {}
    for v in ("compatible", "decoupled"):
        for cfg in configs:
            k = Counter((((g["hard"]["uid"], cfg) in solved), ((g[v]["uid"], cfg) in solved)) for g in groups.values())
            counts[v, cfg] = (k[True, True], k[True, False], k[False, True], k[False, False])
            probs[v, cfg] = exact(k[True, False], k[False, True])
    adjusted = holm(probs)
    print(f"\nPaired comparisons ({len(probs)} tests, exact McNemar, Holm-adjusted)")
    print(f"{'control':11s} {'configuration':18s} {'both':>5s} {'hard only':>9s} {'ctrl only':>9s} {'neither':>7s} {'Holm p':>7s}")
    for (v, cfg), (a, b, c, d) in counts.items():
        print(f"{v:11s} {cfg:18s} {a:5d} {b:9d} {c:9d} {d:7d} {ptext(adjusted[v, cfg]):>7s}")

    print("\n2. Coverage by seed (24 groups each), hard / compatible / decoupled")
    for cfg in MAIN:
        cells = []
        for seed in (1, 2, 3, 4):
            sub = [g for g in groups.values() if g["hard"]["hardness"]["seed"] == seed]
            cells.append("/".join(str(sum((g[v]["uid"], cfg) in solved for g in sub))
                                  for v in ("hard", "compatible", "decoupled")))
        print(f"{cfg:18s} " + "  ".join(f"s{s}: {c:9s}" for s, c in zip((1, 2, 3, 4), cells)))


def study(name, title, solved_col="solved_within_10", keys=("arm", "config")):
    path = R / "studies" / name / "runs.csv"
    rows = list(csv.DictReader(path.open()))
    cover, total = Counter(), Counter()
    for r in rows:
        key = tuple(r.get(k, "") for k in keys)
        total[key] += 1
        cover[key] += int(r[solved_col])
    print(f"\n{title} [{name}/runs.csv, column {solved_col}]")
    for key in sorted(total):
        print("  " + " / ".join(key).ljust(46) + f"{cover[key]:4d} of {total[key]}")


def main():
    campaign()
    print("\n3. Follow-up studies")
    study("replication", "Replication, 96 new groups (seeds 5-8), 10 s")
    study("long", "300 s study, LAMA-first and Lazy FF", "solved_within_300")
    study("long_sss", "300 s study, A* with LM-cut and SSS", "solved_within_300")
    study("orders", "Reordering and renaming, 10 s (version 0 = archived files)", keys=("ordering", "arm", "config"))
    study("effects", "Effect-matched controls, 10 s")
    study("independent", "Madagascar MpC, 10 s (cohort A = seeds 1-4, B = seeds 5-8)", keys=("cohort", "arm"))


if __name__ == "__main__":
    main()
