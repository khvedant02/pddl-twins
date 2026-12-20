# S3: fresh-seed replication of the matched hardness groups

Confirmatory replication of the 10 s portfolio comparison on 96 new groups
(seeds 5–8). `PROTOCOL.md` fixed the endpoints before the first search; its
SHA-256 is the `protocol` record at the top of `records.jsonl`.

## Design actually run

- Tasks: `scripts/generate_hardness.py` with the `hardness` command line of
  `experiments/configs/full.json`, except `--seeds 5,6,7,8`:

  ```sh
  python3 -B scripts/generate_hardness.py --output runs/extension/replication/hardness \
      --pairs blocks:satellite,blocks:gripper --n 8,12,16,20 --demand parity,nae,sat3 \
      --sat-ratio 4.26 --seeds 5,6,7,8 --variants hard,compatible,decoupled \
      --optimal-timeout 0 --ucs-max-states 0 --jobs 2
  ```

  All 288 tasks were accepted and none rejected. `inputs.zip` holds every task
  directory (domain, problem, witness, certificate) and the manifest.
- Search: `python3 -B -m scripts.ext_replication --run`. Configurations
  lama_first, lazy_gbfs_ff, astar_lmcut and astar_lmcut_sss, one run per task
  and configuration, 10 s total CPU including the shared translation (translation
  limit 600 s as in the campaign), 4096 MiB process-tree watchdog polled every
  50 ms, 9000 MiB machine guard, three workers, planner
  487e33cd68c8-release_no_lp-7d82bed73e34. Every returned plan and every
  witness was replayed in the native engine within the same worker slot.
- Deviation from the first plan: the limit is 10 s, not 60 s, because of the
  deadline. There are no 60 s results.

## Files

- `records.jsonl`: one `run` line per (task, configuration) with translation
  sizes, CPU, memory, expansions, status, actions and native verdicts, plus
  `session` lines (start/end time, load average, host stamp without names,
  planner identity) and the `protocol` line. Paths, process ids and names
  are not recorded.
- `cohort_checks.json`: the campaign's offline acceptance checks
  (`hardness_analysis.audit_cohort`), per-task constraint records as in
  `scripts/hardness_task_records.py` and the Proposition 2 prefix counts
  of `scripts/parity_prefixes.py` for the 32 new parity groups.
- `summary.json`, `runs.csv` (one row per task and configuration) and
  `coverage.csv` (coverage per configuration, variant, pair, size and demand).

## Auditing

```sh
python3 -B -m scripts.ext_replication        # full audit: replays every plan in Python
                                              # and recomputes cohort_checks.json from inputs.zip
python3 -B -m pytest -q tests/test_ext_replication.py   # quick audit and headline numbers
```

The audit checks that the protocol was recorded before the first run, that
every one of the 1,152 attempts is present once with the expected key, input
hashes and metadata, that CPU budget classification and plan records are
consistent, that every plan and witness was natively replayed, and replays
each plan again in Python. It then recomputes every number in `summary.json`.
Pooled results use the archived 10 s attempts in `evidence/campaign/runs`.

## Headline (10 s, 96 groups)

Coverage hard / compatible / decoupled: LAMA-first 22/96/19, Lazy FF
23/96/21, LM-cut 18/48/17, LM-cut + SSS 37/60/51. Primary tests (exact
McNemar, Holm over three): LAMA-first H vs C 0 vs 74 discordant
(p = 3.2e-22), Lazy FF H vs C 0 vs 73 (4.2e-22), SSS H vs D 1 vs 15
(5.2e-4). All three replicate the archived direction. Searches ran
03:52:47–04:30:29 UTC (2,262 s wall, 7,355 CPU s); 508 plans, 0 memory-outs,
0 late plans. The full audit (including the cohort recomputation) passed.
