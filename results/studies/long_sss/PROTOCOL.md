# S5 long_sss: LM-cut with stubborn sets at 300 s, hard vs decoupled — predeclared protocol

Written before the first search of this study (2026-12-15, about 08:45 UTC).
Its SHA-256 is recorded in the `protocol` line that precedes the first run
record in `records.jsonl`. Nothing below changes after outcomes are seen.

## Sample and schedule

The archived hard and decoupled tasks of `evidence/inputs.zip` (96 groups:
seeds 1–4, pairs blocks:satellite and blocks:gripper, n in {8, 12, 16, 20},
demand types parity, NAE and 3-SAT), unchanged bytes. Seed blocks run in
order 1, 2, 3, 4. A block holds the 24 hard and 24 decoupled tasks of one
seed, interleaved (hard then decoupled of the same group), ordered by pair,
demand and n. Hard stop 10:25 UTC: live searches are killed and recorded as
non-final. Only complete seed blocks (all 48 tasks final) enter the analysis.

## Measurement

Planner 487e33cd68c8-release_no_lp-7d82bed73e34 through
`experiments/runner.py`, configuration astar_lmcut_sss
(`astar(lmcut(),pruning=atom_centric_stubborn_sets())`), one run per task,
300 s total CPU limit with the shared translation charged, 4096 MiB
process-tree watchdog polled every 50 ms, 9000 MiB machine guard,
memory-pressure check before every admission, every plan replayed natively.
4 concurrent workers (declared deviation from the campaign's 3); fall back to
3 on memory pressure or three guard suspensions. Solved within T s iff a
replayed plan was returned with total CPU at most T; 10 s and 60 s outcomes
are read from the same runs.

## Endpoints (complete seed blocks only)

1. Primary: paired decoupled-vs-hard coverage at 300 s, exact two-sided
   McNemar test on the groups.
2. Coverage of each variant at 10, 60 and 300 s; agreement of the 10 s
   outcomes with the archived campaign.
3. Breakdown by n, parent pair and demand type. All returned plans must be
   optimal (A* with an admissible heuristic); any non-optimal plan is reported
   as an error.
