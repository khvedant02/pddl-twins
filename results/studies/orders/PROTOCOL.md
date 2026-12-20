# S2: ordering and renaming robustness (protocol, written before the first search)

Written 2026-12-20, before any search of this study. Hash recorded in `PROTOCOL.sha256`.

## Question
Does the hard/compatible coverage contrast of LAMA-first and Lazy FF at 10 s survive
semantically irrelevant changes to the PDDL: the order of action definitions, predicate
declarations, initial-state atoms and goal conjuncts, and the names of actions?

## Sample
The 96 archived matched groups (seeds 1–4), hard and compatible arms, from `evidence/inputs.zip`.
Ordering 0 is the unmodified task; orderings 1–3 are seeded permutations plus a bijective
renaming of action names (keyed hash of group, ordering and old name; H and C of a group share
the renaming of shared actions). 768 task variants. Equivalence is verified before search
(canonical form equality and replay of the renamed certified witness). All 768 verified
(`python3 -B -m scripts.ext_orders --check`).

## Search
`python3 -B -m scripts.ext_orders --run --out runs/extension/orders.jsonl --workers 2`.
Configurations lama_first and lazy_gbfs_ff, 10 s total CPU including translation, 4096 MiB
watchdog at 50 ms, 9000 MiB machine guard, shared harness `scripts/ext_common.py`, planner
487e33cd `release_no_lp`. **Two workers** instead of the campaign's three, to leave memory
headroom on the shared machine; CPU-time limits make outcomes insensitive to worker count at 10 s.
Every returned plan is replayed natively on the variant and, mapped back, on the original task.

## Analysis (fixed now)
Primary: for each configuration and each ordering 1–3, the exact McNemar test of hard vs
compatible coverage over the 96 groups (Holm over the 6 tests). The contrast "survives" if all
six are significant at .05 after Holm.
Secondary: range of hard coverage across orderings 0–3; number of groups whose hard outcome
flips across orderings; agreement of ordering 0 with the archived campaign outcomes.
Null or partial results are reported as they are.
