# Study I: an independent SAT-based planner (Madagascar MpC)

Protocol: `PROTOCOL.md` (sha256 in `PROTOCOL.sha256`, written 2026-12-20 15:08 UTC before the first
study search; one pilot run disclosed there). Records: `records.jsonl` (frozen with
`scripts.ext_common.freeze`, private-string check passed). Per-run table: `runs.csv`. Summary:
`summary.json`. Test: `tests/test_ext_independent.py`. Build patches: `madagascar_patches.diff`.

Reproduce the audit: `python3 -B -m scripts.ext_independent --audit evidence/extension/independent/records.jsonl`.

## Results (10 s total CPU, 4096 MiB, MpC defaults with `-Q -m 3000`)

| Cohort | Groups | Hard | Compatible | Decoupled | Hard vs compatible (hard-only : control-only, Holm p) | Hard vs decoupled |
|---|---:|---:|---:|---:|---|---|
| A (seeds 1–4) | 96 | 48 | 96 | 51 | 0 : 48, p = 2.8e-14 | 9 : 12, p = 1 (unadjusted .66) |
| B (seeds 5–8) | 96 | 48 | 96 | 50 | 0 : 48, p = 2.8e-14 | 12 : 14, p = 1 (unadjusted .85) |

- 576 attempts: 389 solved, 187 timeouts, 0 memory-outs, 0 no-plan exits, **0 crashes**. Every returned
  plan replayed natively and is at least as long as the certified optimum.
- Hard coverage by n = 8/12/16/20: A 22/15/7/4, B 21/16/7/4 (of 24 each); compatible 24 at every n.
- Median CPU seconds (hard / compatible / decoupled): A 8.96 / 0.29 / 7.49; B 9.63 / 0.29 / 9.08.
- On groups solved in both arms, the hard task took more CPU than its compatible control in 43 of 48
  groups in each cohort (median ratio 1.41 in A, 1.86 in B; median ratio of CDCL conflicts 4.2 and 4.8).
- Plan quality: compatible plans are optimal in 48 of 96 per cohort; hard plans in 9 of 48 (A) and 8 of
  48 (B); median length over optimum 1.05 (compatible) and 1.10–1.11 (hard).
- The identical hard counts (48 and 48) in the two cohorts are real: different tasks are solved.

Reading: the hard/compatible coverage contrast is not specific to Fast Downward. A SAT-based planner
with no shared code shows it in both cohorts, with no group solved on the hard side only. The decoupled
control, which helps LM-cut with stubborn sets in the Fast Downward runs, does not help MpC: its coverage
equals the hard tasks' within noise. This matches the analysis in the paper, where the decoupled control
removes dead ends that delete relaxation misses; a SAT planner does not use delete relaxation, and the
decoupled demand system is a constraint problem of the same type and size.

## Deviations from the protocol

1. **Workers and admission.** The protocol fixed two workers and admission only at macOS memory-pressure
   level 1. After 25 tasks the machine reported level 2 ("warn", from other applications and the runs'
   1.2–1.5 GiB footprints) and admission stalled, so the run was stopped (SIGTERM, live run killed and not
   recorded) and resumed with one worker, admitting at level 1 or 2 and never at level 4. In the event,
   every run of the resumed session started and ended at level 1 (`pressure_before`/`pressure_after`), the
   machine guard never suspended a run, and the first 25 records were kept. Limits are on CPU time, but
   contention between concurrent runs can shift CPU times slightly, so a task close to the 10 s limit could
   change outcome with the worker count (MpC's median hard-task CPU time is about 9 s).
2. Nothing else changed: one configuration, 10 s, 4096 MiB, both cohorts complete.

## Planner identity

Madagascar 0.99999 from `MADAGASCAR.TAR` (sha256 9cb89fe1…8620), built on arm64 macOS with Apple clang
21.0.0, Bison 2.3 and flex 2.6.4; three portability patches (`madagascar_patches.diff`); binary `MpC`
sha256 4768b988…af3e. The planner sources live in `planner/external/` (gitignored), so these hashes and
the diff are the record of what ran.
