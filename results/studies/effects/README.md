# S1: effect-count-matched compatible controls at the 10 s protocol

Does the hard/compatible coverage gap persist when the compatible control adds
no more demand effects per option action than the hard task? This repeats the
2 s exploratory pilot (`scripts/effect_pilot.py`) at the paper's protocol on
all 32 archived parity groups.

## Design actually run

- Groups: the 32 archived full-rank parity groups (pairs blocks:gripper and
  blocks:satellite, n in {8, 12, 16, 20}, seeds 1–4).
- Arms, as in `scripts/effect_pilot.py`: `hard` and `compatible` are the
  archived files; `parent` and `matching` rewrite the demand effects of the hard
  domain with `scripts/balanced_compatible.py` (six demand effects per option
  action, every allocation compatible; parent-specific achiever counts kept, or
  no repeated demand signature). They are derived from `evidence/inputs.zip`
  at audit time and not stored.
- Search: `python3 -B -m scripts.ext_effects --run`, using the shared harness
  `scripts/ext_common.py`.
  Configurations lama_first, lazy_gbfs_ff, astar_lmcut, astar_lmcut_sss;
  10 s total CPU including the shared translation (translation limit 600 s),
  4096 MiB watchdog polled every 50 ms, 9000 MiB machine guard, three workers,
  seeded shuffled task order, configuration order rotated per task, planner
  487e33cd68c8-release_no_lp-7d82bed73e34. All four arms were measured in
  this session, including the archived hard and compatible tasks. Every plan
  was replayed natively.

## Files

`records.jsonl` (one `run` line per task and configuration, plus `session`
lines), `summary.json`, `runs.csv` (one row per task and configuration) and
`coverage.csv` (coverage and optimal plans per configuration, arm, pair, size).

## Auditing

```sh
python3 -B -m scripts.ext_effects                       # full audit, replays every plan in Python
python3 -B -m pytest -q tests/test_ext_effects.py       # quick audit and headline numbers
```

The audit rebuilds all 128 tasks from `evidence/inputs.zip`, checks the record
key (task bytes, configuration, limits, planner), metadata, budget
classification and plan records, replays every plan, and compares the
re-measured hard and compatible outcomes with the archived campaign
attempts (`campaign_agreement`: agreement of solved status, identical
expansions and identical plans on jointly solved tasks).

## Headline (10 s, 32 parity groups)

Coverage hard / compatible / parent-matched / signature-matched: LAMA-first
3/32/32/32, Lazy FF 3/32/32/32, LM-cut 4/16/16/16, LM-cut + SSS 12/20/20/20;
no group is solved on the hard side only in any of the 12 comparisons
(Holm-adjusted exact McNemar p = 4.5e-8 for both greedy planners against each
control). The re-measured hard and compatible outcomes agree with the
archived 10 s attempts on 64/64 tasks per configuration, with identical
expansions and plans on every jointly solved task. Searches ran
04:33:05–04:45:46 UTC (761 s wall, 2,406 CPU s).
