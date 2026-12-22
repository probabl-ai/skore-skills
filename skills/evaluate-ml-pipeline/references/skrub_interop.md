# SkrubLearner + skore.evaluate — the interop pattern

_In an experiment of the journal, call `exp.run(...)` with these same arguments: it forwards them
to `skore.evaluate` and saves the report. The examples show the `skore.evaluate` call shape._

_Pattern (durable across library versions). For per-version signatures of `skore.evaluate`,
`Project`, the report classes, or the `SkrubLearner` fit shape, use `inspect.signature` and `help`
in a cell against the installed library._

`skore.evaluate(...)` is a dispatcher: for this one learner it returns an `EstimatorReport` or a
`CrossValidationReport`. Feeding it a `SkrubLearner` (the learner returned by `make_learner()` on a
skrub DataOps graph) requires the **env-dict-style** fit shape, not the sklearn-style `(X, y)`.

This doc spells out both shapes, when each applies, and how the evaluation cell uses the
env-dict path. Examples illustrate the call shape; an actual run requires the approved source,
real inputs, matching smoke, and evaluation confirmation described in `SKILL.md`.

## Two fit shapes — pick by estimator type

### Sklearn-style — `(X, y)` positional

For any estimator that fits via `estimator.fit(X, y)`:

```python
from sklearn.linear_model import LogisticRegression
import skore

report = skore.evaluate(LogisticRegression(), X, y, splitter=0.2, n_jobs=1)
```

`X` and `y` are passed positionally (or by keyword). This example assumes an agreed independent-row
holdout. A plain estimator has no DataOp `cv`; pass the approved cross-validator explicitly when the
agreement requires CV. A locked `cv` on a DataOp is reused by omitting `splitter=`. An explicit
non-null `splitter=` overrides that `cv` and drops `split_kwargs`. See
`references/metadata-routing.md`.

### Env-dict-style — `data={"<var>": ...}`

For a `SkrubLearner` (the only common case), the learner's `fit` method takes a
**single mapping** keyed by the names of the `skrub.var(name=...)` declarations in the DataOps
graph:

Omit `splitter=`. The locked `cv` is already on `mark_as_X`. Passing a non-null `splitter=` drops
`split_kwargs`. An omitted `splitter=` with no DataOp `cv` is an 80/20 holdout, which is the holdout
lock only. See `evaluate-ml-pipeline/references/metadata-routing.md`.

```python
import skore

learner = build_learner()
report = skore.evaluate(
    learner,
    data={"table": raw_table},
    n_jobs=1,
)
```

`X` / `y` and `data` are **mutually exclusive** — pick the form that matches your estimator.
`SkrubLearner` only accepts `data`; calling `skore.evaluate(skrub_learner, X, y)` raises.

## Why env-dict for SkrubLearner

The DataOps graph carries _named_ source variables — `table`, `history_source`, `predict_grid`,
`weather_source` — that get bound at fit time. A sklearn-style `(X, y)` call only binds two unnamed
slots; it can't express "here's the raw history and prediction grid, the graph derives X and y from
there". The env-dict is the natural shape for source-bound variables.

The keys in `data={...}` must exactly match the `skrub.var(name)` declarations in the graph. Common
shapes:

| Graph root                                                 | env-dict                                                 |
| ---------------------------------------------------------- | -------------------------------------------------------- |
| `skrub.var("table")`                                       | `data={"table": raw_table}`                              |
| `skrub.var("X")`, `skrub.var("y")`                         | `data={"X": X_array, "y": y_array}`                      |
| `skrub.var("predict_grid")`, `skrub.var("history_source")` | `data={"predict_grid": grid, "history_source": history}` |

Bind the raw tables loaded from the data files, not ephemeral paths or learned features. See
`build-ml-pipeline/references/source-binding.md` for the source-vs- materialized binding decision.

## What `evaluate` returns

The return type depends on `splitter`:

| `splitter`                                                                | Report type                                                         |
| ------------------------------------------------------------------------- | ------------------------------------------------------------------- |
| `float` (e.g. `0.2`)                                                      | `EstimatorReport` — single train/test split                         |
| A scikit-learn or project cross-validator (`KFold`, `GroupKFold`, custom) | `CrossValidationReport` — multi-fold                                |
| omitted, DataOp has `mark_as_X(cv=...)`                                   | `CrossValidationReport` — reuses the DataOp `cv` and `split_kwargs` |
| omitted, no DataOp `cv`                                                   | `EstimatorReport` — single 80/20 holdout                            |
| `"prefit"` on a fitted learner; `data` is the test binding only           | `EstimatorReport` — the shipped test table                          |

An explicit non-null `splitter=` always overrides a DataOp `cv` and drops `split_kwargs`. Omit
`splitter=` when the locked `cv` is on the marker. `splitter="prefit"` is the exception: the learner
is already fitted on the training table, and `data` binds only the test table. Do not concatenate
the two tables, and do not pass the training table into that call. See
`references/metadata-routing.md`.

```python
fitted = learner.fit({"table": train_df})
report = skore.evaluate(
    fitted,
    data={"table": test_df},
    splitter="prefit",
    n_jobs=1,
)
```

Confirm the exact dispatch rules via Python inspection (`inspect.signature(skore.evaluate)` + the
docstring) against the installed skore version — the dispatch table can evolve.

Inspect public APIs, never private internals, using `sk kernel probe` (never a session cell):
`inspect.signature(skore.EstimatorReport.checks.summarize)` or
`inspect.signature(skore.EstimatorReport.metrics.summarize)` on the class. For skrub DataOp
methods, inspect an instance: `ns = skrub.var("x").skb; inspect.signature(ns.apply)` (also
`ns.mark_as_X`, `ns.mark_as_y`, `ns.make_learner`). Never use `.__get__`, `type(...)`, or private
`skore._*` / `skrub._*` paths.

## Custom metrics on a SkrubLearner

A comparison metric that is not a skore default attaches with `.skb.with_scoring(...)` before
`.skb.make_learner()`, whether or not it needs row metadata. Row-aligned kwargs such as per-row
sample weights are DataOps aligned with the marked X rows. They are not CV `split_kwargs`. See
`references/custom-metrics.md`.

After `skore.evaluate`, the attached name is a row in `report.metrics.summarize().frame()`.

## Persisting to the Project store

Every report goes under a **unique attempt key** in the kernel's `project` (a `skore.Project` with
`mode="sk"`) so future runs can read it back (`sk report list`, or the `audit-ml-pipeline`
skill). Read `templates/materialize.py`: compute checks, persist once, and resolve exactly one
report ID. Do not reuse a key to overwrite an experiment or automatically retry an ambiguous
save. Reusing a key does not overwrite: `put` keeps the older report and stores the new one under
a counter-suffixed key (`key-2`, `key-3`, ...), so `frame["key"] == report_key` will silently
return the older report. Use the printed Report ID / persisted key to read back.

## Reading back later

The skore Project keys reports by an internal id (a long hash), not by the user-facing string key.
A key that was reused is stored under a suffix, so filter by the printed Report ID (or the
persisted key) rather than the original `report_key`. To retrieve, `summarize()` first:

```python
frame = project.summarize().frame()
ids = frame.index[frame["key"] == persisted_key].tolist()
if len(ids) != 1:
    raise RuntimeError("Report lookup is missing or ambiguous")
report = project.get(ids[0])
report.metrics.summarize().frame()  # task-appropriate headline metrics
```

`project.summarize()` returns a display. `.frame()` is the pandas DataFrame, indexed by id, with
columns: `key`, `date`, `learner`, `ml_task`, `report_type`, `dataset` (hash), plus the per-metric
`<metric>_mean` columns. The lookup filters `key` and reads that index. The exact columns evolve
with skore; inspect the installed API. Do not call `report.checks.summarize()` during read-only
inspection: it can compute missing checks. Audit reads stored evidence instead.

## When `evaluate` is too coarse — escalate

If the default `evaluate(...)` dispatch doesn't fit (you need explicit `train_data=` / `test_data=`
on `EstimatorReport` for this one learner), construct that report class directly. Look up the
signatures with Python inspection against the installed skore version — the kwargs differ between
`EstimatorReport` (uses `train_data` / `test_data`) and `CrossValidationReport` (uses `splitter`).

## Companion references

- `build-ml-pipeline/references/layer_examples.md` — the 3-layer DataOps pattern that produces the
  `SkrubLearner` consumed here.
- `build-ml-pipeline/references/source-binding.md` — when to use source-bound vars vs materialized
  `(X, y)` bindings.
- `evaluate-ml-pipeline` — the call, the locator, and the close. CV wiring is
  `references/metadata-routing.md`.
