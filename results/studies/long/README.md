# S4 long: archived hard tasks at 300 s

The paper's headline compares hard tasks with compatible controls at 10 s.
This study gives LAMA-first and Lazy FF 300 s on the 96 archived hard tasks,
in seed blocks, to show how much of the contrast remains at a 30-times larger
budget. All 96 compatible controls were already solved within 10 s by both
planners in the archive, so only hard tasks run (decoupled tasks would follow
only if every hard block finished before 07:15 UTC).

## Design actually run

See `PROTOCOL.md` (hashed into `records.jsonl` before the first search).
Command: `python3 -B -m scripts.ext_long --run`. 300 s total CPU including the
shared translation, 4096 MiB watchdog polled every 50 ms, 9000 MiB machine
guard, memory-pressure check before every admission, **5 workers** (declared
deviation from the campaign's 3; the harness falls back to 3 on memory
pressure or repeated guard suspensions and records an `event` line), planner
487e33cd68c8-release_no_lp-7d82bed73e34, every plan replayed natively. Hard
stop at 08:20 UTC: live runs were killed and recorded with `final: false`.
Only complete seed blocks are analyzed (`complete_blocks` in `summary.json`).

## Concurrency actually used

The first session (04:46:07 UTC) ran 5 workers. Two LAMA-first memory-outs
(~215–224 s CPU) pushed macOS memory pressure to level 2 at 04:49:56 and the
machine guard suspended runs four times, so the predeclared fallback applied:
the session was stopped with SIGTERM at 04:52:31 (just after its three oldest
runs ended; five younger runs were killed and stored as non-final
`interrupted` lines, then re-run from scratch), a `workers_lowered` event was
recorded, and the study resumed at 04:52:40 with **3 workers** for the rest of
the study. The 11 final attempts of the first session are kept.

## Files

`records.jsonl` (run, session, event and protocol lines), `summary.json`,
`runs.csv` (one row per analyzed task and configuration, with
solved_within_10/60/300 read from the same 300 s run and the archived
10 s outcome).

## Auditing

```sh
python3 -B -m scripts.ext_long                     # full audit of the frozen records
python3 -B -m pytest -q tests/test_ext_long.py     # quick audit and headline numbers
```
