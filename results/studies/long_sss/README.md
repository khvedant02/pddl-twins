# S5 long_sss: LM-cut with stubborn sets at 300 s on hard and decoupled tasks

At 10 s, A* with LM-cut and atom-centric stubborn sets solved 38 hard tasks and
56 decoupled controls of the 96 archived matched groups. This study gives the
same configuration 300 s on all 96 hard and 96 decoupled tasks to test whether
the decoupled advantage survives a thirtyfold budget.

## Design actually run

See `PROTOCOL.md`, hashed into the `protocol` record that precedes the first
run record in `records.jsonl` (the file says "about 08:45 UTC"; it was written
and hashed at 08:32 UTC, immediately before launch). Command:
`python3 -B -m scripts.ext_long_sss --run`. Configuration astar_lmcut_sss, 300 s
total CPU including the shared translation, 4096 MiB process-tree watchdog
polled every 50 ms, 9000 MiB machine guard, memory-pressure check before each
admission, 4 workers (declared deviation from the campaign's 3), planner
487e33cd68c8-release_no_lp-7d82bed73e34, every plan replayed natively. Seed
blocks in order 1 to 4, hard and decoupled task of each group back to back.
Only complete seed blocks enter the analysis.

## Change to the stopping time

The original protocol specified a hard stop at 10:25 UTC. At 09:38 UTC we
decided to finish all four blocks, before the first seed-4 outcome at 09:56:41
UTC. At the stop, 188 tasks had a final record. Four searches were interrupted,
covering both arms of the seed-4 Blocks and Gripper 3-SAT pairs at 16 and 20
units. The continuation recorded the earlier decision in a `deadline_extended`
event at 10:25:01 UTC, set a new stop of 11:05 UTC and restarted just those
four searches from scratch. The per-task CPU and memory limits stayed fixed.
The interrupted records remain in the log and do not enter the paired test.

## Results

All 192 tasks finished by 10:30:06 UTC. At 10, 60 and 300 seconds, coverage
was 38, 40 and 46 for hard tasks and 57, 58 and 60 for decoupled controls.
One decoupled 3-SAT task with Satellite (20 units, seed 3) finished in
9.9737 seconds after missing the original 10-second cutoff. The other 191
outcomes at that cutoff matched the archive. At 300 seconds all 14 discordant
pairs favored decoupling (two-sided exact McNemar p = 0.0001220703125).
All 106 plans were optimal. The other 86 runs timed out.

## Files

`records.jsonl`, `summary.json` (complete blocks, coverage at 10, 60 and
300 s per variant, the paired decoupled-versus-hard McNemar test, breakdowns),
`runs.csv` (one row per analyzed task).

## Auditing

`python3 -B -m scripts.ext_long_sss` re-derives `summary.json` from the
records with the standard library and this repository: it checks the protocol
hash, planner identity and limits, budget classification, that every solved
A* plan has the certified optimal length, and replays every plan in an
independent Python interpreter. `tests/test_ext_long_sss.py` runs the audit on
the n = 8 sample and asserts the headline counts.
