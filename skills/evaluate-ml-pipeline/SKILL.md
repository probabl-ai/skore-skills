---
name: evaluate-ml-pipeline
description: >
  Evaluate one sklearn-compatible learner with the locked validation scheme
  and persist structured skore reports, through the running experiment of the
  skore journal (`exp.run`). The splitter and any non-default score are already
  on the DataOp from `build-ml-pipeline`. This skill writes the call without
  `splitter=`, and the run saves the report. When
  the locked split is the training table and test table that shipped with the
  data, fit on the training table, then pass `splitter="prefit"` with only the
  test table. A dispatched turn returns the report ID; a standalone
  turn owns the close.

  TRIGGER when code calls `cross_val_score`, `cross_validate`,
  `classification_report`, `.skb.cross_validate`, or a handwritten metric
  print, or the user asks to score, evaluate, or run CV on one learner.
  Narrative reads of a persisted report belong to `audit-ml-pipeline`.

  HOW TO USE: before any evaluation call. Read the stops, and emit Pre-flight
  before code. Confirm symbols with `sk kernel probe` or `sk kernel inspect`.
metadata:
  role: helper
  modelTier: medium
---

# Evaluate ML Pipeline

Score one learner and persist the report. The pipeline, the splitter, and any non-default score are
already declared. The entry point is `exp.run(...)` on the running experiment of the project journal:
it calls `skore.evaluate` with the same arguments, stores the report under `exp.name` with the
experiment id, and moves the experiment to the history. Every evaluation goes through an experiment,
so the journal never misses a run. Do not call `skore.evaluate` and `project.put` yourself, and do
not hand-roll `cross_val_score`, `cross_validate`, `classification_report`, or metric prints.

A `SkrubLearner` does not implement sklearn's `fit(X, y)`. `cross_val_score` raises. Call
`exp.run(learner, data={...})` and omit `splitter=`, unless `translation.splitter` is `prefit`.

## The experiment

Get it in the evaluation cell: `exp = project.experiments.get("<id>")`. Build returned its id. It
must be `running` (build started it after the design approval). A `backlog` experiment also runs
(`run` starts it). Any other status, or no experiment for this design, goes back to build: the
design approval creates it. A failed run leaves a `running` experiment `running`; fix the cause and
run again, or ask the user: keep it for later (`exp.release()`) or abandon it
(`exp.abandon(reason)`).

## Human-facing prose

Markdown cells and `#` comments describe this evaluation. Questions and the close use the same
data-science language: not skill ids, `G-*` names, or the CLI.

## Procedure

1. Read the project journal (a cell ending with `project.journal()`: the modelling decisions), the
   experiment (`project.experiments.get("<id>")`: its notes are the approved design), and the
   pipeline and data cells (`sk cell list --json`). Require complete decisions in the journal and an
   approved design. Missing or conflicting decisions load `frame-ml-problem` and stop. Do not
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
   scheme, report metrics, the skore checks, and the save of the report under the experiment. The
   checks are computed when the report is saved and stored with it. When `translation.splitter` is `prefit`, say the model is fitted on
   the training table and scored on the shipped test table. Name the experiment and the fold count
   when known. Timing depends on rows, folds, the learner, and the checks. Do not invent minutes. If
   consent is still pending, preview and stop. Do not silently reduce data, folds, or checks to fit
   a time limit; explain a blocked run and ask before changing its scientific scope.
6. Prepare the complete evaluation source for the approved pipeline. The experiment name is the
   report key. The cell is its saved source: put custom classes/functions in a workspace module (below), and name the data
   files. Do not run an old evaluation cell just to obtain its learner.
7. Read `evaluate-ml-pipeline/templates/materialize.py`. Supply the experiment `exp`, the unfitted
   `learner`, and the `data` bindings. Set `train_data=None`
   normally; for a predefined split, set `train_data` to the training bindings and `data` to the
   test bindings. Run it once with `sk cell add --run --json`, using `n_jobs=1`. If the result
   is `running`, poll `sk cell output <id> --wait 60 --json`; never add the cell again. It is
   the only evaluation and the only save. The report ID is the experiment id. Return it, the cell
   id, and the agreed metric.

For non-user-facing API lookups, never add a cell: confirm signatures with `sk kernel probe`
(runs in an isolated ephemeral Python process without polluting the session kernel) or
`sk kernel inspect --code '<expr>'` for symbols already in the session kernel. Inspect public
accessors directly, never private `_` paths or `.__get__` — see `references/skrub_interop.md`.
No `warnings.filterwarnings` unless the user asks. An unconfirmed signature stays unwritten. End
that probe with `BLOCKED: <class> signature needs an API lookup that cannot run this turn (<why>).`
A matching API result is a satisfied lookup.

## The call

`exp.run` in the saved evaluation source; it takes the arguments of `skore.evaluate`. Omit
`splitter=` so skore reuses the DataOp `cv`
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
report = exp.run(
    fitted,
    data={"table": test_df},
    splitter="prefit",
    n_jobs=1,
)
```

An estimator whose `fit` is `(X, y)` uses the same rule:

```python
fitted_model = LogisticRegression().fit(X_train, y_train)
report = exp.run(fitted_model, X_test, y_test, splitter="prefit", n_jobs=1)
```

`X` / `y` and `data` stay mutually exclusive.

- `SkrubLearner` — `exp.run(learner, data={...})`. Keys are the `skrub.var` names. Interop:
  `references/skrub_interop.md`.
- An estimator whose `fit` is `(X, y)` — `exp.run(estimator, X, y, n_jobs=1)`. A plain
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
before `exp.run`. Do not call `report.metrics.add`. When the scorer is attached, that name is
a row in `report.metrics.summarize().frame()`. For `multioutput-regression`, that frame also has one
row per output. Do not average those rows away in the experiment file. The close may quote the
locked aggregate; the per-output rows stay in the stored report. `exp.run` has no `scoring=`
argument (`references/custom-metrics.md`). If the name is attached and still missing from that
frame, the predictor class is wrong: it must be the mixin, then `BaseEstimator` (`RegressorMixin` or
`ClassifierMixin` first). Go back to build (§ Back to build). `BaseEstimator` alone, and
`BaseEstimator` before the mixin, both fail.

The skore checks are computed when the run saves the report, and stored with it. Do not call
`report.checks.summarize()` before or after the run to store them.

An extra check the user asks for: `references/custom-checks.md`. `exp.run` saves the report in the
same call that evaluates it, so a custom check (`report.checks.add`) cannot be in the stored report.
Say so, run the experiment, then show the custom check read-only on the returned report in a
separate cell. Do not save a second report to store it. Do not invent a check.

```python
report = exp.run(learner, data=data, n_jobs=1)
report
```

`exp.run` stores an `EstimatorReport` or a `CrossValidationReport`, the two reports
`skore.evaluate` returns (`references/reports.md`). This loop scores that one learner with one
`exp.run`.

CV is necessary but not sufficient for any pipeline with history-dependent features.
`skore.evaluate` materializes the graph once with one env-dict and splits indices. The smoke test
exercises a fresh env-dict at predict time. A passing smoke test is still required before the caller
may call the pipeline verified. Do not claim success merely because Python exited zero.

The evaluation cell contains `exp.run(...)` and runs once, so the report is saved once. An audit or an
inspection probe must not call `exp.run`, `skore.evaluate`, or `project.put`. Read a stored report with `project.summarize()` then `project.get(id)`. `get(key)` raises
`KeyError` because `get` is by id. Do not re-run `evaluate` to paper over that.

Pickling limit: a class or function defined in a cell lives in `__main__`. `project.get` in another
kernel and the background media jobs cannot unpickle it. Write such code to a module at the
workspace root instead (`sk file write <name>.py --version null -`, with the code on stdin, or a
cell that writes the file), then `import <name>` in the cell. The kernel's working directory is the
workspace root, so the import works there.

## After the run

End the evaluation cell directly with `report` right after `report = exp.run(...)`. Do not add
`project.summarize()`, `before_ids`, or metric `print(...)` boilerplate after it. Ending
with `report` renders the Report preview widget directly below the cell and updates it whenever the
cell reruns.

The save prints the report URL. The report ID is the experiment id (`report.id == exp.id`). Read
the metrics from the cell output or `sk report list --key <experiment name> --json`.
Do not call `sk show report-summary` for a report already returned at the end of that cell (that
would display it twice). Use `sk show` only for additional views (`sk show report-metrics --prop
report=<id>`, `sk show checks-summary --prop report=<id>`, `sk show prediction-error --prop
report=<id>`, `sk show roc-pr-confusion --prop report=<id>`). Do not invent a browser link.

If evaluation or persistence fails, report the actual error and whether the report was saved. A
failure inside the save does not imply no report exists. Before retrying, run `sk report list --key
<experiment name> --json` and read the experiment status. Reopen an existing report rather than rerunning evaluation. If persistence is ambiguous, say so; do not auto-retry.

## End of turn

When another skill dispatched this turn, pass the report ID (the experiment id) and cell id up and return after
the run and checkpoint preview above. Otherwise this skill owns the close. Optional
report interpretation loads `audit-ml-pipeline`; additional computation needs its own user
agreement.

### Checkpoint

Standalone only. 2–6 sentences of the result, grounded in the headline or, when audit was skipped,
the persisted report. If audit ran, ground the story in its Checks and Metrics. Do not invent a
metric.

If the project has goals, add `sk goal evaluate --json` (or `sk show goals`) to the story: met
or not, and the report with the best value. Return the report ID and the cell id after the narrative.
The run already recorded the outcome in the journal history. Missing metrics remain unavailable, not
guessed.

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

Either way, write no `exp.run` this turn.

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
- [ ] The experiment is running in the journal; its notes are this design
- [ ] The one run is one cell (`sk cell add --run`)
- [ ] exp.run omits splitter=
      (or splitter="prefit" and only the test table is passed)
- [ ] No skore.evaluate, project.put, or checks.summarize around exp.run
- [ ] Smoke: passing for these source/input versions | STOP
```

## References

- `references/metadata-routing.md` — the locked `cv` stays on the DataOp; evaluate omits
  `splitter=`.
- `references/skrub_interop.md` — env-dict and `(X, y)` call shapes.
- `references/reports.md` — the two reports a run stores.
- `references/custom-metrics.md` — a non-default metric via `with_scoring`.
- `references/custom-checks.md` — a check the user asked for.
- `templates/materialize.py` — the only evaluation cell.
