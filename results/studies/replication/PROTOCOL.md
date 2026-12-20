# S3 replication: predeclared protocol

Written before any planner search on the new tasks. Its SHA-256 and the time it
was recorded are logged in the run log and in the first session record of
`records.jsonl`. Nothing below is changed after outcomes are seen.

## Sample

96 new matched groups from `scripts/generate_hardness.py` with the command line
of the `hardness` set in `experiments/configs/full.json`, except `--seeds 5,6,7,8`
(seeds 1–4 were used by the archived campaign). Pairs blocks:satellite and
blocks:gripper, n in {8, 12, 16, 20}, demand types parity, NAE and 3-SAT
(ratio 4.26), variants hard (H), compatible (C) and decoupled (D). A group
enters the analysis only if all three variants are accepted and certified by the
generator and pass the same offline checks as the archive (exhaustive
allocation check against demand effects, structural lower bound, witness
replay, native witness replay with the certified optimum as minimum cost). Any
rejected group is reported and excluded without replacement.

## Measurement

Fast Downward planner identity 487e33cd68c8-release_no_lp-7d82bed73e34 through
`experiments/runner.py` (run_translate, run_planner, validate_plans). Configs
lama_first, lazy_gbfs_ff, astar_lmcut, astar_lmcut_sss. One run per
(task, config). Translation runs once per task with the campaign translation
limit (600 s, 4096 MiB) and its CPU time is charged to every configuration.
Total CPU limit 10 s (scope cut from the originally planned 60 s; no 60 s
results are collected). Process-tree watchdog polled every 50 ms with a
4096 MiB per-run limit and the campaign's 9000 MiB machine guard, exactly three
concurrent workers, task order a fixed seeded shuffle. A task counts as solved
by a configuration iff the run returned a plan, the plan replays in the native
engine, and translation plus search CPU is at most 10 s. Memory-outs,
translation failures and errors count as unsolved and are reported separately.

## Primary endpoints (Holm-adjusted over these three, two-sided alpha 0.05)

1. LAMA-first: paired H-vs-C coverage over the 96 new groups, exact two-sided
   McNemar test on the discordant pairs.
2. Lazy FF (lazy_gbfs_ff): paired H-vs-C coverage, exact two-sided McNemar.
3. LM-cut with atom-centric stubborn sets (astar_lmcut_sss): paired D-vs-H
   coverage, exact two-sided McNemar.

The archived campaign found C > H for 1 and 2 and D > H for 3. A test
replicates if its Holm-adjusted p is below 0.05 with the archived direction.
Results are reported whatever they show; a non-replication is a finding.

## Secondary (descriptive, unadjusted unless stated)

- Expansion ratios (H/C for the greedy configurations, H/D for
  astar_lmcut_sss, plus H/C and H/D for every configuration) on pairs solved by
  both members, exact two-sided sign test on the differences.
- Coverage by size, parent pair and demand type; plain LM-cut counts.
- Shortest-plan counts: solved runs whose plan cost equals the certified optimum.
- Pooled with the archived seeds 1–4 at 10 s (192 groups): the same three
  McNemar tests on the pooled pairs, reported unadjusted and Holm-adjusted.
- Percentile bootstrap intervals (2,000 resamples over groups, seed 0) for
  paired coverage differences.
- Proposition 2 check for the 32 new parity groups: open, extendable and hidden
  dead-end half-prefix counts as in `scripts/parity_prefixes.py`.
- Constraint-graph components and satisfying-allocation counts as in
  `scripts/hardness_task_records.py`.

The analysis code is `scripts/ext_replication.py` (offline audit mode).
