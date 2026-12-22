---
name: build-ml-pipeline
description: >
  Declare a skrub DataOps graph from the data source to the predictor after
  framing is locked. Stateless steps use `.skb.apply_func`. Stateful steps use
  `.skb.apply`. After the graph exists, attach the locked splitter and any
  non-default score. No fit, tune, report persistence, or `skore.evaluate`.

  TRIGGER when writing or editing any link from data source to predictor
  (loaders, preprocessing, features, composition, the final estimator),
  including a pure-Python function on that path, a step added or reordered, a
  bare `sklearn.Pipeline` as the top-level, or a request to build a pipeline,
  classifier, or regressor, or what experiment to try next.

  HOW TO USE: before the first declarative line and on every structural edit.
  Read the stops and emit Pre-flight before code. Confirm new names with
  `sk kernel probe` or `sk kernel inspect` (never create a cell for API probes).
metadata:
  role: helper
  modelTier: big
---

# Build ML Pipeline

Declare a skrub DataOps graph, then attach the locked splitter and any non-default score. Smoke is
the last step here. Do not fit, tune, persist reports, or call `skore.evaluate`.

## Human-facing prose

Markdown cells, design-note Method text, and `#` comments describe this pipeline. Questions and
the checkpoint use the same data-science language: not skill ids, `G-*` names, or the CLI.
Authoring hints stay in this skill.

**X marker** is `.skb.mark_as_X()`. **Predict grid** is the rows to score. **Cross-row step** reads
other rows (lag, rolling, group-agg, side join). **Layers 1 / 2 / 3** are sources, the grid plus
marker, and features after the marker.

## Procedure

1. Read the project journal (a cell ending with `project.journal()`: the modelling decisions and
   the context), the experiments (`project.experiments.frame()`), the design and source cells
   (`sk cell list --json`), and the data files. EDA is optional supplied evidence for matching input
   versions, not a prerequisite. Missing or conflicting modelling decisions in the journal load
   `frame-ml-problem` and stop. Resume or choose the experiment below. Once
   the proposal is agreed, state Question, Motivation, Method, and Risks, then use `sk ask`:
   Approve / Modify / Stop unless this exact design is already approved. An explicit user reply
   approving this exact design is required; a note cannot grant approval. A scientific design
   change requires renewed approval. Missing data contract: explain and stop. On **Approve**, record
   the experiment in the journal (§ Experiment record) before any pipeline cell.
2. Emit 1–3 sentences before the first write: this is preparation of an unfitted
   `build_learner`, then smoke. Declaration does not train; smoke fits a small real-data slice, not
   full-dataset evaluation. Do not invent a duration. Say it once. If approval is pending, preview
   only.
3. Emit Pre-flight. Tick a box only with evidence from this turn.
4. Declare `build_learner` (Rule 1–3). Sources, features, and the estimator first. Then attach `cv`
   and any non-default score from `translation`, still before `.skb.make_learner()`. Use
   `sk kernel probe` or `sk kernel inspect` (not a cell) for every new symbol. No warning filters unless the
   user asks.
5. Run the declarations in one cell with `sk cell add --run`; that cell is the pipeline source.
   If the result is `running` or `pending`, poll `sk cell output <id> --wait 60`; never add the
   cell again. Custom classes and functions go in a workspace module
   (`references/source-binding.md`), not in the cell.
   Record the design and framing as a markdown cell (`sk cell add --markdown`), naming the
   experiment, the source cell id, and the data files. Store the same design text as the
   experiment notes (`exp = exp.update_notes(text)`) when it changed since the approval. Source defines the learner without fitting, evaluating, or
   saving reports. Read `references/source-binding.md` before binding the data.
6. Load `smoke-test-ml-pipeline` with the approved design and the matching source cell and data files.
   Failure → fix the graph here. Do not loosen the assertion. Do not evaluate. Do not claim smoke is
   green without a run cell for these versions.
7. After successful smoke, the checkpoint below, then quote the design question, smoke result, and
   evaluation scope in 2–4 lines: what the answer authorizes. Use `sk ask`, Evaluate
   (Recommended) / Modify / Stop, and stop (`sk ask --resume <id>` while it is pending). Do not
   write `skore.evaluate` or `exp.run`. **Modify** → edit, update the experiment notes, then smoke
   again. **Stop** → `sk ask`: **Keep it for later** (`exp.release()`, back to the backlog) or
   **Abandon** (`exp.abandon(reason)`, with the user's reason). If the user answers **Evaluate**,
   load `evaluate-ml-pipeline` with the experiment id.
   Successful smoke is not that answer. An existing report does not authorize another fit.

`locked` means the modelling decisions in the journal are complete. `translation.*` below
names those agreed choices, not a CLI response or a lock. The kernel keeps variables between cells,
but a restart loses them: keep source and inputs in cells and named files.

### Checkpoint

After successful smoke, before the Evaluate menu. 2–6 sentences: what was declared, that smoke is
green, the learner. Ground them in Method. Do not invent a metric. No locator yet.

Then return the experiment id and the source and smoke cell ids.

### Experiment record

One experiment of the journal per design. Its `name` is the report key that evaluation stores, so
pick a short unique slug `NN-what-changes` (`NN` is the next number after the experiments already
in `project.experiments.frame()`). Its `question` is the design Question. Write it in one cell:

```python
from skore.agent import create_experiment

exp = create_experiment(
    project, "01-dummy-baseline", "Does the pipeline run end to end?",
    status="backlog", notes=design_text,
)
exp = exp.start()
exp
```

- A picked Backlog experiment already exists: `exp = project.experiments.get("<id>")`, then
  `exp = exp.update_notes(design_text)` and `exp = exp.start()`.
- A `running` experiment the user names is resumed: get it and do not start it again.
- Every write returns a new handle; keep the returned one (`exp = exp.<call>()`). A stale handle or
  a second session raises `JournalConflictError`: get the experiment again and ask before a retry.
- A duplicate name is rejected: pick the next number.

## Choosing or resuming an experiment

**Resume beats menu.** If the user names an existing experiment, read its design and source
cells and resume it. Do not ask how to start again or treat a same-named experiment as the latest
version. Missing context is a question, not permission to invent a design. Reuse an available user
approval only for the unchanged design; changed framing, inputs, or scientific scope need review.

With no existing design, the first experiment implements the agreed baseline unless the user
explicitly asks for a different experiment. Do not silently upgrade a dummy predictor. For later
experiments, offer only choices supported by available evidence: a proposal from supplied EDA, a
`backlog` experiment of the journal, a supplied follow-up from an earlier audit or the user, or
discussion. An explicit choice skips this
menu. The journal is the backlog and the history. Do not invent either, or a winning model.

For a user idea, a named document, or discussion, load `manage-ml-backlog` (shape an idea). Do not shape or save the
idea here. If the user only asked to discuss or save an idea, stop after that skill returns; saving
an idea is not a request to build it.

For an EDA proposal, read the relevant evidence. Restate one proposal, citing the findings that
motivate it, then use `sk ask`: Yes / No. No or Stop writes nothing. An explicit confirmation
already given for that proposal is enough; do not ask again. The baseline choice or a selected
supplied follow-up already identifies the idea and does not need this extra proposal gate. Ask for
any missing Method facts before writing its design.

Proposal confirmation is not design approval. Populate Question, Motivation, Method, and Risks, then
obtain the design approval in step 1 before code. Keep unsupported claims and unavailable inputs in
the open questions. Missing measurements do not authorize a pipeline change. A request only to
discuss the next experiment performs no fit or evaluation.

## Entry contracts

Implement the approved design. Do not silently upgrade it.

- **Locked baseline** — the one token in the agreed baseline choice. `dummy` is `DummyClassifier` /
  `DummyRegressor` in the normal DataOps graph; it checks that the path runs. `logistic`,
  `seasonal_naive`, `group_mean`, and `production` are that one comparison model. Inspect the class.
- **EDA-backed** — only Method-cited findings. A missing choice stops for a question. A temporal
  finding is the locked `cv`, not a license for three layers, lags, or `AlignXy` unless Method names
  those steps.
- **Backlog / discussion** — Method is the boundary.

On a feature, transform, or leakage question, use supplied evidence and ask for missing decisions.
A methodology question that needs sources loads `research-ml-practice` if available, in depth
mode; its note is evidence, not approval. If a decision requires new exploratory measurements, name each as
an open EDA question and offer to load `explore-ml-data`; do not invent findings or run EDA here. A
measurement request is not design approval.

## Rule 1 — Skrub DataOps is the pipeline entry point

Root at `skrub.var(...)`, not a bare `sklearn.Pipeline`. `skrub.X` / `skrub.y` are not roots (S4).
If the user asks for `sklearn.Pipeline` or `build_pipeline()`, do not import `Pipeline`, even as an
inner estimator. Redirect to `skrub.var` and `build_learner` returning
`predictions.skb.make_learner()`. Do not illustrate the refusal with a `Pipeline([...])`
constructor.

```python
import skrub
from sklearn.ensemble import HistGradientBoostingRegressor

TARGET_COL = "target"


def build_learner():
    """Return the unfit learner (skrub SkrubLearner)."""
    data = skrub.var("table")
    X = data.drop([TARGET_COL], strict=False).skb.mark_as_X()
    y = data[TARGET_COL].skb.mark_as_y()
    predictions = X.skb.apply(
        HistGradientBoostingRegressor(random_state=0), y=y
    )
    return predictions.skb.make_learner()
```

`translation.task` `multioutput-regression` predicts every column in `translation.targets` together.
Drop all of them from X. `y` stays a DataFrame, one column per output:

```python
TARGET_COLS = ["load", "temp"]
from sklearn.ensemble import RandomForestRegressor

X = data.drop(TARGET_COLS, strict=False).skb.mark_as_X()
y = data[TARGET_COLS].skb.mark_as_y()
predictions = X.skb.apply(
    RandomForestRegressor(random_state=0), y=y
)
```

Use an estimator that fits a numeric target matrix, such as `RandomForestRegressor` or `Ridge`. When
the chosen estimator fits only one output, wrap it with `MultiOutputRegressor`. Confirm both symbols
with Python inspection. Do not use `MultiOutputClassifier` for this task, and do not leave a target
column in X. One column still uses `TARGET_COL` as above. Details: `references/common_patterns.md`.

A quick traditional baseline uses `skrub.tabular_pipeline` (or `TableVectorizer`) plus one
task-appropriate estimator. Confirm both with Python inspection. Do not hand-tune columns or search
hyperparameters here. Other shapes: `references/common_patterns.md`.

## Rule 2 — Mark X early; featurize after

Per-row math and fit-time encoders: marker on the loaded frame. Any cross-row step: marker upstream
of that step. Code for the three layers, including the loader-baked horizon refusal:
`references/layer_examples.md`. Read it before proposing Layer 2.

`value=` is preview only. Do not bake a relative path into the pipeline source. Bind raw Polars
tables when the cell runs. The examples use Polars operations; convert only for a downstream
API that requires pandas.

## Splitter and scoring, after the graph

Read the agreed framing choices. Attach on the existing X marker, then `.skb.make_learner()`. skrub
requires `cv=` whenever `split_kwargs` is set. Integer `cv` is not a splitter. Evaluate omits
`splitter=` so skore reuses this `cv` (`evaluate-ml-pipeline/references/metadata-routing.md`).

That `cv` copies the locked deployment: a scored fit contains only rows that deployment would
already have seen. The shapes below are the usual ones. When the deployment is a different
structure, open `references/custom-splitter.md` and write `split` for that setting.

- `scheme` `date_time` — open the time series section of `references/custom-splitter.md`. `cv=` is
  the saved class that section describes. Build one of those splitters per entry in
  `translation.horizons`. Each one is one predictor. `split_kwargs` carries the timestamp values.
  The timestamp column is the one the EDA or the text shipped with the data already names. Ask which
  column holds the timestamps only when those sources do not name one. `time_role` `covariate` keeps
  that column in the features. `sort_key` drops it from the features and still passes it in
  `split_kwargs`.
- `splitter` `GroupKFold` — `cv=GroupKFold(n_splits=<folds>)` and
  `split_kwargs={"groups": data["<translation.groups>"]}`.
- `splitter` `KFold` — `cv=KFold(n_splits=<folds>)` and empty `split_kwargs`.
- `splitter` `prefit` — the data already has a training table and a test table. No `cv`. The graph
  loads the training table only. Do not add the test table as a second source, and do not
  concatenate the two files. Both tables share the schema the loader expects, including the target.
  The experiment binds the test table later. Do not call `train_test_split`.
- Independent-row holdout (`report` `EstimatorReport` and `splitter` null) — no `cv`. This holdout
  is one split drawn from a single table. It is not the shipped train/test pair. A single
  temporal/grouped holdout still needs an explicit matching splitter. Missing framing is not
  permission to use the default holdout.

Scoring uses `translation.metric`. For `multioutput-regression`, skore already shows each output of
MSE, RMSE, MAE, and R² (`multioutput="raw_values"`). The locked comparison is still one number, so
attach `.skb.with_scoring(...)` for that name with an explicit aggregation: `uniform_average` unless
the user named `variance_weighted` or a weight per output. That aggregate is the headline. Leave the
per-output metrics in the report. For any other task, if the name is one skore already reports
(regression: MSE, RMSE, MAE, R²; binary: accuracy, precision, recall, F1, ROC-AUC; multiclass: macro
and micro variants; multilabel: per-label and averages), do not attach a scorer. Otherwise
`.skb.with_scoring(...)` in this same late step. The callable shape is
`evaluate-ml-pipeline/references/custom-metrics.md`. Do not pass `scoring=` to `skore.evaluate`.

Do not write `skore.evaluate(...)` here. Do not call `train_test_split` from pipeline code.

## Rule 3 — Attach: stateless function, stateful estimator

- `.skb.apply_func(fn)` — output depends only on the current row and constants.
- `.skb.apply(estimator)` — learns on training, reapplies on test.
- `skrub.deferred` — rare; only when combining several DataOps and no skrub joiner fits. Default is
  `apply_func`. Details: `references/source-binding.md`.

A custom class is the mixin, then `BaseEstimator`. The mixin is the first base. That order matters:
`BaseEstimator` first hides the mixin, because `BaseEstimator.__sklearn_tags__` is resolved before
it and does not call through. A transformer is `TransformerMixin, BaseEstimator`. A predictor is
`RegressorMixin, BaseEstimator` or `ClassifierMixin, BaseEstimator`. `BaseEstimator` alone has no
`score`, so skrub never exposes `SkrubLearner.score` and a `with_scoring` name never appears in
`summarize()`. Details: `references/common_patterns.md`.

Would the output change on the training subset versus the whole frame? Yes → `.skb.apply`. Means,
medians, quantiles, vocabularies, target encoding, TF-IDF: stateful.

```
STOP — target encoding / apply_func. When the user asks for
`def target_encode` + `.skb.apply_func`: refuse. Do not paste
the leaky function body and then the fix. Propose sklearn
TargetEncoder (or TransformerMixin, then BaseEstimator) via
`.skb.apply`. Inspect the signature.
```

## Reproducibility

Completed experiments stay runnable. Keep prior source cells and their data files
intact. Do not reconstruct them from a metric or silently substitute a new pipeline. Details:
`references/reproducibility_mechanics.md`.

- **Option 1** — a default-preserving flag on the existing function. Small append. The default keeps
  prior callers unchanged (`include_calendar_features: bool = False`).
- **Option 2** — a new function called only from the new experiment.
- **Option 3** — branch the module. Last resort.

Three or more flags, or a flag that changes an existing caller's default → Option 2, or stop. After
the change, rerun the affected smoke tests with their exact source/data versions.

## Stops

### S0b. Modeling decisions are not locked

- **Rule:** modeling decisions must be complete and consistent before any declaration.
- **Recovery:** load `frame-ml-problem`. An unsupported split stops with no pipeline. Do not invent
  the table.

### S1. Missing dependency

`import skrub` / `sklearn` failure: load `sk-env` if available to add it after the user agrees; otherwise name the package and stop. Do not substitute
`sklearn.Pipeline`. A rendering failure alone does not justify changing the approved learner.

### S2. Symbol from memory is forbidden

Every new skrub, sklearn, or skore name comes from `inspect.signature` or `help` via
`sk kernel probe` or `sk kernel inspect` (never a session cell), or a matching API result read
this turn.

Inspect public accessors directly, never private `_` paths or `.__get__` — see
`evaluate-ml-pipeline/references/skrub_interop.md`.

### S4. `skrub.X` / `skrub.y` are not graph roots

Root on `skrub.var("<source>", value=preview)`. An existing `skrub.X` graph: show the alternative
and ask. Do not auto-rewrite. Catalogue: `references/source-binding.md`.

```
Refuse: skrub.X / skrub.y are not graph roots (S4).
They bake the marker at the source and defeat Layer 1.

Alternative (refactor — ask before rewriting):
  data = skrub.var("table")
  X = data.drop([TARGET_COL], strict=False).skb.mark_as_X()
  y = data[TARGET_COL].skb.mark_as_y()
```

### S5. Late `mark_as_X` when any feature is cross-row

The marker sits upstream of every cross-row step. Symptom:
`len(predictions) != n_predict_grid_rows`, `feature_steps=[]`, or a wrapper whose job is to filter
NaNs the pipeline produced. Recovery: `references/layer_examples.md`. Do not loosen smoke.

A loader that computes `y = col.shift(-H)` and then marks X is S5 and S6. Horizon lives in Layer 2.
Do not invent a wrapper estimator that shifts, `dropna`s, or filters nulls.

### S6. Layer 1 doesn't know the question

Loaders describe what data exists. Horizon, lag, window, and task filters belong in Layer 2+. If an
external consumer could not derive the step without knowing the task, push it past Layer 1.

## Pre-flight — emit before any code

```
Pre-flight (build-ml-pipeline):
- [ ] sklearn, skrub, skore import
      Evidence: cell output.
- [ ] Python inspection for new skrub and sklearn symbols this turn
- [ ] Each skrub.var binds a raw source, not a baked path
- [ ] mark_as_X placement (loaded frame, or predict grid if cross-row)
- [ ] Layer 1 has no horizon, lag, or task filter
- [ ] cv on mark_as_X matches translation
      (date class | GroupKFold | KFold | no cv on holdout
      | prefit: training table only, test table not joined)
- [ ] Non-default translation.metric uses with_scoring
      before make_learner (n/a for a listed skore default;
      required for a multi-output regression aggregate)
- [ ] Pipeline source cell and data files recorded; no path literal in `build_learner`
- [ ] Experiment `running` in the journal, notes = approved design
      Evidence: the experiment cell output.
```

Re-emit it with evidence before the final message.

## References

- `references/layer_examples.md` — three layers. Read before proposing Layer 2.
- `references/source-binding.md` — identifier versus materialized roots.
- `references/reproducibility_mechanics.md` — Option 1 / 2 / 3.
- `references/common_patterns.md` — tabular shapes with code, including a custom predictor (mixin,
  then `BaseEstimator`).
- `references/custom-splitter.md` — the split copies the locked deployment. The time series section
  is the date splitter when `translation.scheme` is `date_time`.
- `evaluate-ml-pipeline/references/metadata-routing.md` — evaluate omits `splitter=`.
- `evaluate-ml-pipeline/references/custom-metrics.md` — a score that is not a skore default.
