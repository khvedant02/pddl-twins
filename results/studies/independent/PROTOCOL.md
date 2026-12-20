# Study I: an independent planner (protocol, written before the first study search)

Written 2026-12-20 15:08 UTC, before any search of this study except the pilot disclosed below.
Hash recorded in `PROTOCOL.sha256`.

## Question
Every result in the paper comes from one planner implementation (Fast Downward). Does the
hard/control coverage contrast also appear for a planner that shares no code with Fast Downward?
We use Madagascar MpC (Rintanen), a SAT-based planner: it encodes bounded-horizon planning as
propositional satisfiability and solves it with its own CDCL solver and planning heuristic.

## Planner
- Source: `MADAGASCAR.TAR` from research.ics.aalto.fi, sha256
  `9cb89fe11946869daa87ae26a92692ce8a2c731c3d310e5ae46de449fe618620` (Madagascar 0.99999).
- Build on arm64 macOS, Apple clang 21.0.0, GNU Bison 2.3, flex 2.6.4:
  `make GCCOPTIMIZE="-O3 -fgnu89-inline -Wno-error=implicit-function-declaration -Wno-error=implicit-int -Wno-error=int-conversion -Wno-error=incompatible-pointer-types" LINKFLAGS=""`
  (the Makefile's GCC-only flags and `-static` do not work with Apple clang).
- Three portability patches, none touching search or encoding logic (full diff in
  `madagascar_patches.diff`): `%define parse.error verbose` → `%error-verbose` for Bison 2.3;
  prototypes for seven functions in `translate2sat.c` that were used before their definition;
  `#include <xmmintrin.h>` guarded to x86 (no intrinsic is used).
- Binary `MpC` sha256 `4768b988854438bf3bcf01e6da7fee65a3683d8f2936f5d1da9604839ca1af3e`.
  The banner's "amd64" is a hardcoded string.
- One configuration: MpC defaults (E-step plans, planning heuristic, seed 0) with
  `-Q -m 3000` (IPC plan output; MpC's own memory cap below the watchdog). No other
  configuration, budget or plan semantics will be added after seeing results.

## Sample
- Cohort A (primary): the 96 archived matched groups (seeds 1–4) of `evidence/inputs.zip`,
  hard, compatible and decoupled arms: 288 tasks.
- Cohort B (replication): the 96 fresh-seed groups (seeds 5–8) of
  `evidence/extension/replication/inputs.zip`, same arms: 288 tasks. Run after cohort A.

## Search
`python3 -B -m scripts.ext_independent --run --cohort A --workers 2`, then `--cohort B`.
10 s total process CPU (parse, grounding, invariants, encoding and solving), enforced by the
harness (RLIMIT_CPU plus the 50 ms watchdog); 4096 MiB per-run watchdog; 9000 MiB machine guard;
two workers, admission only at macOS memory-pressure level 1. Every returned plan is replayed
natively (`experiments.runner.validate_plans`) and its length is compared with the certified
optimum (MpC is not an optimal planner).

Statuses: solved (plan returned, replayed, within 10 s), timeout, memory_out, no_plan (normal
exit without a plan before the limit), crash (any other signal or return code). A crash is a
harness or build failure to investigate and is never counted as a task outcome; the audit test
fails if any crash remains.

## Pilot disclosure
Before this protocol, MpC was run once on one study task to check the build and the plan
format: `parity_blocks-satellite_n08_s1_hard` (cohort A) was solved in 0.15 s with a plan of
length 24 (the optimum), and the plan replayed natively. The harness was then checked on the
non-study probe task only.

## Analysis (fixed now)
Primary, per cohort: exact McNemar tests of hard vs compatible and hard vs decoupled coverage
within 10 s over the 96 groups; Holm over the four tests (two per cohort).
Secondary: coverage per n; median CPU time per arm; on groups solved in both arms, the median
hard/control ratio of CPU time and of CDCL conflicts and the number of groups where the hard arm
is slower; plan length relative to the optimum.
The paper's claim is that the hard arm is harder than its controls. If MpC solves the hard arms
as easily as the controls, the contrast is specific to heuristic forward search, and that is
reported as it is.
