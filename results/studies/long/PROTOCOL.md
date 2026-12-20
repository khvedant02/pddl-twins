# S4 long: the archived hard tasks at 300 s — predeclared protocol

Written before the first search of this study. Its SHA-256 is logged in the
run log and in the `protocol` record that precedes the first run record in
`records.jsonl`. Nothing below changes after outcomes are seen.

## Sample and schedule

The 96 archived hard tasks of `evidence/inputs.zip` (seeds 1–4, pairs
blocks:satellite and blocks:gripper, n in {8, 12, 16, 20}, demand types
parity, NAE and 3-SAT), unchanged bytes. The schedule runs in seed blocks:
the 24 (pair, n, demand) cells of seed 1 first, then seed 2, 3 and 4. Within a
block the order is fixed (pair, demand, n) and the configuration order
alternates from task to task. If all four hard blocks finish before
07:15 UTC, the same run continues with the 96 archived decoupled tasks in the
same block order. Hard stop at 08:20 UTC: live searches are killed and
recorded as non-final; only complete seed blocks (all 24 tasks x 2
configurations final) enter the analysis. Incomplete blocks are listed but
excluded.

## Measurement

Planner 487e33cd68c8-release_no_lp-7d82bed73e34 through
`experiments/runner.py`; configurations lama_first and lazy_gbfs_ff; one run
per task and configuration with a 300 s total CPU limit, translation (600 s
limit) charged; 4096 MiB process-tree watchdog polled every 50 ms; the
campaign's 9000 MiB machine guard (suspend all but the largest run and stop
admissions above it); memory-pressure check before every admission; every
plan replayed in the native engine. A task counts as solved within T seconds
iff a natively replayed plan was returned with total CPU at most T. These
configurations do not change behaviour with the limit, so 10 s and 60 s
coverage are read from the same runs.

**Declared deviation:** 5 concurrent workers instead of the campaign's 3
(author's decision, one per performance core with one left free). If memory
pressure leaves level 1 or the machine guard suspends runs three times, the
harness drops to 3 workers for the rest of the session and records the event.

## Endpoints (all on complete seed blocks)

1. Primary, per planner: hard-task coverage at 300 s compared with the
   archived coverage of the compatible controls of the same groups at 10 s
   (96/96 for both planners in the archive), exact two-sided McNemar test on
   the paired groups (hard solved within 300 s vs compatible solved within
   10 s in the archive).
2. Cumulative hard coverage against total CPU time (every solved run's CPU
   seconds are stored), with coverage at 10, 60 and 300 s.
3. Breakdown by size n, parent pair and demand type.
4. Shortest-plan counts: solved runs whose plan cost equals the certified
   optimum.
5. Reproducibility: agreement of solved-within-10 s with the archived 10 s
   attempts.
6. If decoupled blocks complete, the same coverage numbers for them.

The analysis code is `scripts/ext_long.py` (offline audit; `--partial`
summarizes complete blocks while the run continues).
