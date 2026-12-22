---
name: evaluate-ml-pipeline
description: >
  Evaluate one sklearn-compatible learner with the locked validation scheme
  and persist structured skore reports. The splitter and any non-default score
  are already on the DataOp from `build-ml-pipeline`. This skill writes the
  call without `splitter=` and persists the report. When
  the locked split is the training table and test table that shipped with the
  data, fit on the training table, then pass `splitter="prefit"` with only the
  test table. A dispatched turn returns the report ID; a standalone
  turn owns the close.

  TRIGGER when code calls `cross_val_score`, `cross_validate`,
  `classification_report`, `.skb.cross_validate`, or a handwritten metric
  print, or the user asks to score, evaluate, or run CV on one learner.
  Narrative reads of a persisted report belong to `audit-ml-pipeline`.

  HOW TO USE: before any evaluation call. Read the stops, and emit Pre-flight
  before code. Confirm symbols with `sk kernel probe` or `sk kernel inspect`
  (never create a cell for API probes).
metadata:
  role: helper
  modelTier: medium
---

# Evaluate ML Pipeline

Score one learner and persist the report. The pipeline, the splitter, and any non-default score are
already declared. `skore.evaluate` is the entry point. Do not hand-roll `cross_val_score`,
`cross_validate`, `classification_report`, or metric prints.

A `SkrubLearner` does not implement sklearn's `fit(X, y)`. `cross_val_score` raises. Call
`skore.evaluate(learner, data={...})` and omit `splitter=`, unless `translation.splitter` is
`prefit`.

## Human-facing prose

Markdown cells and `#` comments describe this evaluation. Questions and the close use the same
data-science language: not skill ids, `G-*` names, or the CLI.

## Procedure

1. Read the experiment notes (markdown cells, `sk cell list --json`) and the pipeline and data cells. Require complete framing
   and an approved design. Missing or conflicting decisions load `frame-ml-problem` and stop. Do not
   write an evaluation call. `locked` and `translation.*` below refer to those agreed framing
   choices, not a CLI result or an enforced lock. Inspect declared CV, split metadata, and
   scoring against framing before fitting. Missing or mismatched declarations return to build for
   correction and new smoke, not evaluation-argument overrides.
2. Require a successful smoke for the current source/input versions. Missing evidence loads
   `smoke-test-ml-pipeline`; a failed smoke needing a pipeline fix goes back to build (§ Back to
   build). Do not infer success from a filename.
3. If the user has not already answered **Evaluate** after the design, smoke result, and computation
   scope were presented, use `sk ask` with Evaluate (Recommended) / Modify / Stop, then stop and
   wait for the answer (`sk ask --resume <id>`).
   "Run evaluation" is not consent on a first run. A saved note or existing report does not
   authorize a new fit. Changed source, data, or comparison requires checking the design, rerunning
   smoke, and confirming evaluation again.
4. Use the kernel's `project` (a `skore.Project` with `mode="sk"`, already defined). Do not
   construct another one.
5. Emit Pre-flight, then 1–3 sentences: this is a full-dataset evaluation with the locked
   scheme, report metrics, the skore checks, and `project.put`. The checks are computed in this run
   and stored with the report. When `translation.splitter` is `prefit`, say the model is fitted on
   the training table and scored on the shipped test table. Name the experiment and the fold count
   when known. Timing depends on rows, folds, the learner, and the checks. Do not invent minutes. If
   consent is still pending, preview and stop. Do not silently reduce data, folds, or checks to fit
   a time limit; explain a blocked run and ask before changing its scientific scope.
6. Prepare the complete evaluation source for the approved pipeline with a unique attempt key. The
   cell is its saved source: put custom classes/functions in a workspace module (below), and name the data
   files. Do not run an old evaluation cell just to obtain its learner.
7. Read `evaluate-ml-pipeline/templates/materialize.py`. Supply the unfitted `learner`, `data`
   bindings, and the unique `report_key`. Set `train_data=None`
   normally; for a predefined split, set `train_data` to the training bindings and `data` to the
   test bindings. Run it once with `sk cell add --run --json`, using `n_jobs=1`. If the result
   is `running`, poll `sk cell output <id> --wait 60 --json`; never add the cell again. It is
   the only `skore.evaluate` and the only `project.put`. Return the authoritative report ID, the
   cell id, and the agreed metric.

For non-user-facing API lookups, never add a cell: confirm signatures with `sk kernel probe`
(runs in an isolated ephemeral Python process without polluting the session kernel) or
`sk kernel inspect --code '<expr>'` for symbols already in the session kernel. Inspect public
accessors directly, never private `_` paths or `.__get__` — see `references/skrub_interop.md`.
No `warnings.filterwarnings` unless the user asks. An unconfirmed signature stays unwritten. End
that probe with `BLOCKED: <class> signature needs an API lookup that cannot run this turn (<why>).`
A matching API result is a satisfied lookup.

## The call

`skore.evaluate` in the saved evaluation source. Omit `splitter=` so skore reuses the DataOp `cv`
and `split_kwargs`, unless `translation.splitter` is `prefit`. Passing any other `splitter=` drops
`split_kwargs`. Omitted `splitter=` with no DataOp `cv` is an 80/20 holdout, correct only when
`translation.report` is `EstimatorReport` and `translation.splitter` is null. Wiring:
`references/metadata-routing.md`.

When `translation.splitter` is `prefit`, fit on the training table only, then score the test table.
Confirm `fit` and `evaluate` with Python inspection. Do not pass the training table into `evaluate`.
Omitting `splitter=` here draws a new 80/20 split of the test table. Do not concatenate the two
tables.

```python
learner = build_learner()
fitted = learner.fit({"table": train_df})
report = skore.evaluate(
    fitted,
    data={"table": test_df},
    splitter="prefit",
    n_jobs=1,
)
```

An estimator whose `fit` is `(X, y)` uses the same rule:

```python
fitted_model = LogisticRegression().fit(X_train, y_train)
report = skore.evaluate(
    fitted_model, X_test, y_test, splitter="prefit", n_jobs=1
)
```

`X` / `y` and `data` stay mutually exclusive.

- `SkrubLearner` — `skore.evaluate(learner, data={...})`. Keys are the `skrub.var` names. Interop:
  `references/skrub_interop.md`.
- An estimator whose `fit` is `(X, y)` — `skore.evaluate(estimator, X, y, n_jobs=1)`. A plain
  estimator has no DataOp `cv` to inherit: pass the approved `splitter` explicitly for CV. Omission
  is valid only for the agreed independent-row holdout. The prefit call above is the exception: the
  estimator is already fitted, and `X` and `y` are the test table. The supplied materializer uses
  the DataOp call shape; adapt the call for this interface, not the agreed scheme.

The `cv` on `mark_as_X` is `KFold`, `GroupKFold`, or the date-based class from build. If
`translation` names a `cv` and the marker has none, go back to build (§ Back to build). Do not wire
`split_kwargs` here. Empty `split_kwargs` plus a possible group column → back to build. Do not
default to `KFold`. `translation.splitter` `prefit` is not a `cv` on the marker.

No `Stratified*` for class imbalance. It compresses across-fold variance.

The headline is `translation.metric`. A name on the skore default list in `build-ml-pipeline` needs
no scorer, except `multioutput-regression`: the default regression metrics are per output, and the
locked aggregate must already be `.skb.with_scoring(...)`. Any other name must already be
`.skb.with_scoring(...)` on the prediction DataOp. If it is not, go back to build (§ Back to build)
before `skore.evaluate`. Do not call `report.metrics.add`. When the scorer is attached, that name is
a row in `report.metrics.summarize().frame()`. For `multioutput-regression`, that frame also has one
row per output. Do not average those rows away in the experiment file. The close may quote the
locked aggregate; the per-output rows stay in the stored report. `skore.evaluate` has no `scoring=`
argument (`references/custom-metrics.md`). If the name is attached and still missing from that
frame, the predictor class is wrong: it must be the mixin, then `BaseEstimator` (`RegressorMixin` or
`ClassifierMixin` first). Go back to build (§ Back to build). `BaseEstimator` alone, and
`BaseEstimator` before the mixin, both fail.

An extra check the user asks for after the lock: `references/custom-checks.md`. Subclass
`skore.Check` at module level in a workspace module (below), then `report.checks.add(...)` after
`evaluate` and before `summarize`. `add` extends SKD checks. Do not invent a check. Do not register
one from audit. Confirm `Check` and `checks.add` with Python inspection.

Every evaluation calls `report.checks.summarize()` with no arguments after `evaluate` and after any
`checks.add`, then `project.put`. That stores the check results on the report. Do not pass
`fast_mode` or `ignore`. Confirm `checks.summarize` with Python inspection.

```python
report = skore.evaluate(...)
report.checks.summarize()
project.put(STEM, report)
report
```

Escalate past `evaluate` only when the dispatcher is too coarse (`references/reports.md`):
`EstimatorReport` for one held-out fit, `CrossValidationReport` for per-fold objects. Holdout uses
`EstimatorReport`. This loop scores that one learner with one `skore.evaluate`, one
`report.checks.summarize()`, and one `project.put`.

CV is necessary but not sufficient for any pipeline with history-dependent features.
`skore.evaluate` materializes the graph once with one env-dict and splits indices. The smoke test
exercises a fresh env-dict at predict time. A passing smoke test is still required before the caller
may call the pipeline verified. Do not claim success merely because Python exited zero.

The evaluation cell contains `skore.evaluate(...)` and `project.put(...)` and runs once, so
`project.put` happens once. An audit or an inspection probe must not call
them. Read a stored report with `project.summarize()` then `project.get(id)`. `get(key)` raises
`KeyError` because `get` is by id. Do not re-run `evaluate` to paper over that.

Pickling limit: a class or function defined in a cell lives in `__main__`. `project.get` in another
kernel and the background media jobs cannot unpickle it. Write such code to a module at the
workspace root instead (`sk file write <name>.py --version null -`, with the code on stdin, or a
cell that writes the file), then `import <name>` in the cell. The kernel's working directory is the
workspace root, so the import works there.

## After `put`

End the evaluation cell directly with `report` right after `project.put(report_key, report)` — do
not add `project.summarize()`, `before_ids`, or metric `print(...)` boilerplate after `put`. Ending
with `report` renders the Report preview widget directly below the cell and updates it whenever the
cell reruns.

`Project.put` returns `None`, prints `Stored under key: <stored>` when a duplicate key gets a
counter suffix (`key-2`, `key-3`, ...), and prints the report URL ending in the new report ID.
Read the report ID and metrics from the cell output or `sk report list --key <persisted-key> --json`.
Do not call `sk show report-summary` for a report already returned at the end of that cell (that
would display it twice). Use `sk show` only for additional views (`sk show report-metrics --prop
report=<id>`, `sk show checks-summary --prop report=<id>`, `sk show prediction-error --prop
report=<id>`, `sk show roc-pr-confusion --prop report=<id>`). Do not invent a browser link.

If evaluation or persistence fails, report the actual error and whether the report was saved. A
failure after `put` does not imply no report exists. Before retrying, run `sk report list --key
<key> --json`. Reopen an existing report rather than rerunning evaluation. If persistence is ambiguous, say so; do not auto-retry.

## End of turn

When another skill dispatched this turn, pass the report ID and cell id up and return after
the run and checkpoint preview above. Otherwise this skill owns the close. Optional
report interpretation loads `audit-ml-pipeline`; additional computation needs its own user
agreement.

### Checkpoint

Standalone only. 2–6 sentences of the result, grounded in the headline or, when audit was skipped,
the persisted report. If audit ran, ground the story in its Checks and Metrics. Do not invent a
metric.

If the project has goals, add `sk goal evaluate --json` (or `sk show goals`) to the story: met
or not, and the report with the best value. Return the report ID and the cell id after the narrative.
Then load `manage-ml-backlog` if available, to record the outcome. Missing metrics remain
unavailable, not guessed.

## Back to build

A missing or mismatched `cv` or scorer, a wrong predictor class, and a red smoke test needing a
source change are pipeline fixes that belong to `build-ml-pipeline`. A missing smoke alone loads
`smoke-test-ml-pipeline`. How to return a pipeline fix depends on who loaded this skill:

- **Dispatched** — `build-ml-pipeline` loaded this skill this turn: stop and return to that loop,
  which goes back to build for the fix.
- **Entered directly** — the user asked to evaluate: name the fix in one line and return to
  `triage-ml-task`, which routes the fix to the build stage with the existing
  design and source references. A missing smoke alone loads `smoke-test-ml-pipeline`; do not rebuild
  an unchanged approved design.

Either way, write no `skore.evaluate` this turn.

## Stops

- Smoke missing → smoke. A failed smoke needing a source change → back to build (§ Back to build).
- Empty `split_kwargs` plus a possible group column → back to build (§ Back to build). Do not
  default to `KFold`.
- `import skore` fails → load `sk-env` if available to add it after the user agrees; otherwise name the package and stop. Do not drop back to `cross_val_score`.
- Hyperparameter search, serving, and multi-run tracking are out of scope.
- Do not install packages without the user's agreement.

## Pre-flight — emit before any code

```
Pre-flight (evaluate-ml-pipeline):
- [ ] sklearn, skrub, skore import
- [ ] Framing is complete; DataOp cv matches translation
      (or independent-row holdout / prefit, and the marker has no cv)
- [ ] The kernel's `project` exists
- [ ] The user answered Evaluate for this source/data version
- [ ] Complete source and unique attempt key written before fitting
- [ ] The one run is one cell (`sk cell add --run`)
- [ ] skore.evaluate omits splitter=
      (or splitter="prefit" and only the test table is passed)
- [ ] report.checks.summarize() then project.put
      (no fast_mode, no ignore; after any checks.add)
- [ ] Smoke: passing for these source/input versions | STOP
```

## References

- `references/metadata-routing.md` — the locked `cv` stays on the DataOp; evaluate omits
  `splitter=`.
- `references/skrub_interop.md` — env-dict and `(X, y)` call shapes.
- `references/reports.md` — when `evaluate` is too coarse.
- `references/custom-metrics.md` — a non-default metric via `with_scoring`.
- `references/custom-checks.md` — a check the user asked for.
- `templates/materialize.py` — the only evaluation cell.
