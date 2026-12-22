# Reports a run stores

`exp.run(...)` forwards its arguments to `skore.evaluate(...)` and stores the report it returns. For
one learner that is an `EstimatorReport` (one held-out fit) or a `CrossValidationReport` (one report
per fold). `exp.run` stores nothing else, so a hand-built report class is not an option in the
journal.

| Need                                    | Call                                  | Report                  |
| --------------------------------------- | ------------------------------------- | ----------------------- |
| One score, default metrics, locked `cv` | `exp.run(learner, data={...})`        | `CrossValidationReport` |
| The agreed independent-row holdout      | `exp.run(learner, data={...})`, no cv | `EstimatorReport`       |
| Train table and test table shipped      | fit, then `splitter="prefit"`         | `EstimatorReport`       |
| Per-fold objects                        | the returned `report.reports_`        | `CrossValidationReport` |

For exact signatures and what each report exposes (metrics, inspection accessors, diagnostic plots),
use Python inspection (`sk kernel inspect` or `sk kernel probe`).

## When not to change the call

- Do not trade the locked cv for a holdout to "speed up" a run: one fit is a high-variance estimate.
- Do not loop folds and aggregate scores by hand: the cross-validation report does it, with the
  right per-fold accounting.
