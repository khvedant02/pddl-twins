# S2: ordering and renaming robustness at the 10 s protocol

Protocol: `PROTOCOL.md`, hashed before the first search (`PROTOCOL.sha256`). Run on
2026-12-20 (first search after 05:25 UTC) with `python3 -B -m scripts.ext_orders --run
--out runs/extension/orders.jsonl --workers 2`; audit with
`python3 -B -m scripts.ext_orders --audit evidence/extension/orders/records.jsonl`;
offline test `tests/test_ext_orders.py`.

## Design actually run
96 archived matched groups (seeds 1–4), hard and compatible arms. Ordering 0 is the archived
task; orderings 1–3 permute action definitions, predicate declarations, initial atoms and goal
conjuncts and rename every action bijectively. All 768 variants were verified equivalent before
search. LAMA-first and Lazy FF, 10 s total CPU including translation, 4096 MiB watchdog, 9000 MiB
machine guard, **two workers** (protocol), 1,536 attempts. Every returned plan was replayed natively
on its variant and, mapped back to the original names, on the original task; all passed.

## Results
| Ordering | LAMA-first hard / compatible | Lazy FF hard / compatible | Hard-only groups |
|---|---|---|---|
| 0 (archived files) | 22 / 96 | 23 / 96 | 0 |
| 1 | 17 / 96 | 20 / 96 | 0 |
| 2 | 25 / 96 | 24 / 96 | 0 |
| 3 | 17 / 96 | 21 / 96 | 0 |

- Primary test: all six exact McNemar tests (2 configurations x orderings 1–3) give p < 1e-21;
  the largest Holm-adjusted value is 8.5e-22. The contrast survives, as the protocol defines it.
- Ordering 0 reproduced the archived campaign outcome on all 384 runs.
- Compatible coverage never changed. Hard coverage ranged 17–25 (LAMA-first) and 20–24 (Lazy FF).
- Which hard tasks are solved is sensitive to order: the hard outcome changes across the four
  orderings in 22 groups for LAMA-first and 37 for Lazy FF. Per-task hard outcomes at 10 s should
  therefore be read as samples, not as fixed properties of a task.

## Deviations and post hoc analysis
- The log runs from 05:26 to 09:49 UTC, while the harness recorded 3,680 s of run time; the largest gap
  between log lines is 17 min (08:06–08:23). The machine slept during the run. All limits are on CPU time,
  the machine guard recorded 0 events, and version 0 reproduced all 384 archived outcomes.
- Records were frozen with `scripts.ext_common.freeze` (private-string check passed).
- Post hoc, not in the protocol: median hard/compatible expansion ratio on jointly solved pairs, per version
  0/1/2/3: LAMA-first 12.0, 1.19, 1.56, 1.10 (22, 17, 25, 17 pairs); Lazy FF 16.0, 2.25, 2.68, 3.50
  (23, 20, 24, 21 pairs). The ratios 12 and 16 reported for the original files do not survive reordering;
  the replication's 1.7 (LAMA-first) lies within the range of versions 0–3; its 6.4 (Lazy FF) lies between versions 1–3 (2.25–3.50) and version 0 (16).
