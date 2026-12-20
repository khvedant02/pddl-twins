# pddl-twins

Planning tasks that look the same but differ in difficulty, together with the records needed to check
the results of the paper

> Vedant Khandelwal and Amit Sheth. *Same Optimal Length, Different Difficulty: Matched Planning Tasks
> and Weisfeiler–Leman Limits for Learned Heuristics.* 2026. (arXiv link to be added.)

## The idea in one paragraph

A drop in a planner's coverage does not say *why* the tasks were harder. Longer plans, more search, or
something else are all possible. The paper therefore builds **matched groups** of three classical
planning tasks. The three tasks have the same objects, the same ground action names, the same initial
state, the same goal and the same optimal plan length. They differ only in which goal facts each
option action achieves:

- in the **hard task**, the options a plan picks early must fit together, and many early choices lead
  to dead ends that the delete relaxation cannot detect;
- in the **compatible control**, every combination of options reaches the goal;
- in the **decoupled control**, the dependencies stay but each one involves only a single source domain.

Within 10 seconds, Fast Downward's LAMA-first and Lazy FF solve all 96 compatible controls but only 22
and 23 of the 96 hard tasks, although each pair has the same optimal plan length.

## What this repository contains

This is a **partial release**. It is meant for reading and for checking the paper's numbers.

| Folder | Contents |
|---|---|
| `tasks/` | 72 sample tasks: 24 of the 192 matched groups, all with seed 1. They cover every demand type (parity, not-all-equal, 3-SAT), both domain pairs (Blocks with Satellite, Blocks with Gripper) and every size (n = 8, 12, 16, 20 units). |
| `results/campaign/` | All planner runs of the main campaign, for all task sets, and per-task metadata (no PDDL). |
| `results/studies/` | The follow-up studies, each with the protocol fixed before its first run. |
| `results/other/` | Run records of the smaller analyses in the paper. |
| `check/` | Two short Python scripts that replay the sample plans and recompute the paper's counts and tests. |

**Not included:** the task generator, the experiment pipeline, and the other 504 matched tasks. The
repository therefore does not let you generate new tasks.

## Checking the results

You need Python 3.8 or newer. No packages or planners are required.

```
git clone https://github.com/khvedant02/pddl-twins.git
cd pddl-twins
python3 check/replay.py
python3 check/tables.py
```

`check/replay.py` checks, for each of the 72 tasks, that:

1. the PDDL files and the plan match the hashes in the certificate;
2. the plan is executable and reaches the goal;
3. the plan's length equals the certified optimal length.

It should end with `72 of 72 tasks: witness plan valid, reaches the goal, and its length equals the
certified optimal length`.

`check/tables.py` prints the numbers behind the paper's main claims:

| Claim in the paper | Where it appears in the output |
|---|---|
| LAMA-first and Lazy FF solve 96 and 96 compatible controls, but 22 and 23 hard tasks (10 s) | Section 1, rows `lama_first` and `lazy_gbfs_ff` |
| Hard task against each control, for all 11 planner configurations (22 exact McNemar tests, Holm-adjusted) | Section 1, "Paired comparisons" |
| The gap appears in every seed | Section 2 |
| The gap recurs on 96 new groups (seeds 5–8) | Section 3, replication |
| A 300 s budget adds no hard task for LAMA-first and three for Lazy FF | Section 3, 300 s study (22 and 26 of 96) |
| A* with LM-cut and stubborn sets at 300 s | Section 3, 300 s study with SSS |
| The gap survives reordered and renamed task files | Section 3, reordering |
| The SAT planner Madagascar solves all compatible controls and 48 of 96 hard tasks in each sample | Section 3, Madagascar |

## File formats

### A task folder

Each folder in `tasks/` is named `<demand>_<domains>_n<units>_s<seed>_<variant>`, for example
`parity_blocks-satellite_n08_s1_hard`. It holds four files:

- `domain.pddl` and `problem.pddl`: a grounded STRIPS task;
- `witness.plan`: an optimal plan, one action per line;
- `certificate.json`: the certified optimal length (`lower_bound` = `upper_bound`), the SHA-256 hashes of
  the three files above, the demand clauses, the planted allocation, and the counts of objects, facts
  and actions.

`tasks/index.csv` lists all 72 tasks with their group, variant, demand type, domains, size, seed,
optimal length, and the `uid` that the run records use.

### Run records

- `results/campaign/runs.jsonl` has one JSON object per line. Records with `"type": "run"` are planner
  attempts: task `uid`, planner configuration, CPU limit, status, CPU time, and whether the task was
  solved within the limit. Records with `"type": "validation"` confirm that a returned plan was replayed
  successfully.
- `results/campaign/sets/*.tasks.json` gives, for each task of each set, its family, size, seed,
  variant and optimal cost.
- Each folder in `results/studies/` has a `PROTOCOL.md` (written before the study ran), a `runs.csv`
  with one row per run, a `summary.json`, the raw `records.jsonl` and a `README.md` with the study's
  results.

## Notes

- Runs used Fast Downward revision 487e33cd (10 s CPU and 4 GiB memory unless a study says otherwise)
  and Madagascar 0.99999 (MpC). Every plan a planner returned was replayed.
- Records of tasks outside the sample refer to them only by `uid`.
- Some study protocols and READMEs refer to scripts (`scripts/...`), task archives (`inputs.zip`) and a
  Madagascar build patch (`madagascar_patches.diff`). These belong to the unreleased pipeline and are not
  included. The protocols are left unchanged so that their recorded hashes still match.
- In each `certificate.json` the `schema` field was set to `pddl-twins-certificate-v1` for this
  release. No other field was changed.
- The task domains are built from the standard Blocks, Satellite and Gripper planning benchmarks.

## Citation

```
@misc{khandelwal2026samelength,
  author = {Vedant Khandelwal and Amit Sheth},
  title  = {Same Optimal Length, Different Difficulty: Matched Planning Tasks and
            {Weisfeiler--Leman} Limits for Learned Heuristics},
  year   = {2026},
  note   = {arXiv preprint, link to be added}
}
```

## Licence

All rights reserved. You may view, download and run the contents to check the paper's results. Any
other use needs written permission from the authors. See [`LICENSE`](LICENSE).
