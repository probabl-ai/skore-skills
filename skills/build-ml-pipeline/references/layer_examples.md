# Layer examples — worked code

Three worked examples for rule 2's "mark X early, featurize after" shape. `SKILL.md` has the
three-layer rule + decision criterion in prose; this file has the code you copy / adapt from.

## IID flat-table — marker on the loaded source frame

When no feature step looks across rows, Layer 2 collapses to "load the data, mark it as X/y, done".
The early-mark rule reduces to "split columns into X and y on the source frame, then chain features
after".

```python
def build_learner():
    data = skrub.var("table")
    X = data.drop(["id", "target"], strict=False).skb.mark_as_X()
    y = data["target"].skb.mark_as_y()

    X = X.skb.apply_func(feature_engineering_step)
    predictions = X.skb.apply(predictor, y=y)
    return predictions.skb.make_learner()
```

Supply the approved feature function and predictor; bind the raw table when the cell runs.
See `references/source-binding.md`.

## Counter-example — loader-baked target shift (Don't)

The rationalization the "Layer 1 doesn't know the question" Stop condition blocks. The target shift
in the loader assumes the framing _"we want to predict load HORIZON hours ahead"_; an external
consumer of the source would derive the raw hourly series, not this output. The horizon belongs to
**Layer 2**, never Layer 1.

```python
# Don't.
def load_supervised_frame(data_dir):
    raw = read_csvs(data_dir)
    # ↓ target shift — relates rows; requires knowing the horizon
    shifted = raw.with_columns(load.shift(-HORIZON).alias("y"))
    # ↓ drop_nulls on a shifted column — filter by cross-row result
    return shifted.drop_nulls("y")

data = data_dir.skb.apply_func(load_supervised_frame)
X = data.drop("y").skb.mark_as_X()   # marker is "early" only on paper
y = data["y"].skb.mark_as_y()
```

The trap: the smoke test passes trivially (the downstream graph is IID, so no cross-row reaches
downstream of the marker to break), and the CV report looks fine — which feels like a green light.
But the next experiment that adds lagged-load features against the raw hourly history cannot compose
with this loader, because the loader has already collapsed the source into a single horizon-specific
materialization. Fix by pushing the shift into the Layer-2 aligner below.

## History-dependent — early-mark with upstream reference

Layer 1 has at least _two_ roots: one or more raw history sources

- a `predict_grid` describing the rows we want predictions for (a time range, a list of group IDs, a
  `(group, time)` set — whatever shape the problem requires). Layer 2 produces an aligned `{X, y}`
  from those roots. Layer 3's history-dependent feature step takes the X DataOp _and_ the raw
  history DataOp; the feature function joins real values onto every row in the predict grid.

The `align_xy` shape (a small stateful estimator that produces `{X, y}` at fit and `{X, y=None}` at
predict) is one way to encode Layer 2 — straightforward, lets `mark_as_X` / `mark_as_y` come
immediately after. Other shapes work too (e.g. two parallel `apply_func` branches that each produce
X-aligned rows from `predict_grid` + `history`, marked separately); pick whichever expresses the
alignment most clearly for the data.

Look up the underlying skrub DataOp / `mark_as_X` / `mark_as_y` signatures with Python inspection
against the installed skrub version.

### Inside the aligner — JOIN, not SHIFT+DROP

The most common Layer-2 mistake is to write the aligner as a `shift(-HORIZON) → drop_nulls("y")`
two-step. That's the forbidden wrapper-NaN-filter anti-pattern dressed in a Layer-2 disguise: it
silently drops the cold-start rows the smoke test exists to catch. **Renaming the class doesn't
change the shape.**

The right shape is a **JOIN**: target-time `t + HORIZON` lookup against the history table. The
inner-join keeps only rows where the target time exists in history. At predict time `y` is `None`
(you're predicting it); the X side is just the predict grid passed through.

**The pattern is library-agnostic.** The example below uses polars for concreteness
(`grid.join(target, on=[...], how="inner")`). The point is the JOIN; the syntax is illustration.

## Worked target-time join and history features

This restores V2's `AlignByHorizon` and lag-join example with raw tables instead of
loaders. History is a Polars frame with `timestamp`, `region`, and `load`; the prediction grid has
`timestamp` and `region`. Grid timestamps are **prediction origins**, not target times. Observations
are assumed available at their timestamps. Publication delays need a different availability rule.
The example uses an approved dummy baseline, not a recommendation to change the user's estimator.
Timestamp is a covariate here; if agreed to be only a sort key, drop it after lag extraction and
before vectorization, retaining the timestamp metadata on the X marker.

```python
import polars as pl
import skrub
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.dummy import DummyRegressor


class AlignByHorizon(TransformerMixin, BaseEstimator):
    """Align (predict_grid, history) → {X, y} via a target-time JOIN.

    `transform` does NOT call `.drop_nulls()` / `.dropna()` /
    `.filter()`. If you find yourself adding row-filtering inside
    `transform`, you have built the forbidden wrapper-NaN-filter
    pattern (see `SKILL.md` S5). Fix the join instead.
    """

    def __init__(self, horizon_hours: int = 24):
        self.horizon_hours = horizon_hours

    def fit(self, env, y=None):
        # Stateless join; no learned parameters to fit.
        return self

    def fit_transform(self, env, y=None):
        grid = env["predict_grid"]          # rows we want predictions for
        history = env["history"]            # raw load by (timestamp, region)

        # Build a target-time view of history: for each historical
        # observation at time `t`, expose its load value under the key
        # `target_time = t - HORIZON`. The join below then picks that
        # value as `y` for grid rows at `t - HORIZON`.
        target = history.with_columns(
            target_time=pl.col("timestamp")
            - pl.duration(hours=self.horizon_hours)
        ).select(
            pl.col("target_time").alias("timestamp"),
            pl.col("region"),
            pl.col("load").alias("y"),
        )

        # Inner JOIN: only rows where the target time exists in history.
        aligned = grid.join(
            target, on=["timestamp", "region"], how="inner",
            validate="m:1", maintain_order="left",
        )
        return {"X": aligned.drop("y"), "y": aligned["y"]}

    def transform(self, env):
        # Predict time: y is unknown; the X side is just the grid.
        # NO row filtering, NO drop_nulls — the grid is exactly what
        # the caller wants predictions for.
        return {"X": env["predict_grid"], "y": None}


def add_lag_features(predict_grid, history, lags=(0, 24, 168)):
    out = predict_grid
    for lag in lags:
        if lag < 0:
            raise ValueError("A feature cannot look up future load")
        lagged = history.select(
            (pl.col("timestamp") + pl.duration(hours=lag)).alias("timestamp"),
            "region",
            pl.col("load").alias(f"lag_{lag}h"),
        )
        out = out.join(
            lagged, on=["timestamp", "region"], how="left",
            validate="m:1", maintain_order="left",
        )
    return out


def build_learner(cv, horizon_hours=24, lags=(0, 24, 168)):
    history = skrub.var("history")
    predict_grid = skrub.var("predict_grid")
    aligned = skrub.as_data_op(
        {"predict_grid": predict_grid, "history": history}
    ).skb.apply(AlignByHorizon(horizon_hours))
    grid = aligned["X"]
    X = grid.skb.mark_as_X(cv=cv, split_kwargs={"times": grid["timestamp"]})
    y = aligned["y"].skb.mark_as_y()
    features = X.skb.apply_func(add_lag_features, history, lags=lags)
    features = features.skb.apply(skrub.TableVectorizer())
    predictions = features.skb.apply(DummyRegressor(), y=y)
    return predictions.skb.make_learner()
```

Supply the agreed date splitter accepting `times`; see `references/custom-splitter.md`. Because
these markers use prediction origins, a training row's label is observed at origin + horizon:
require that time to precede the validation origin by the agreed gap. Do not pass KFold for this
time deployment. Build one learner and matching splitter per agreed forecast horizon.

At training, the inner join keeps only grid rows whose target time exists in history. It validates
unique history keys rather than silently multiplying rows. Missing observed target values still need
an explicit data decision, not silent imputation. At prediction, `transform` returns the unchanged
grid, including rows whose targets are not yet observed. Left joins preserve cold-start rows; the
approved predictor/preprocessing must support their missing lag values.

Put all these definitions in the pipeline source cell. Bind the history and grid files in
a cell; do not close over a file handle. For a smoke test, use disjoint real training
and prediction grids and a fresh prediction binding. Assert exact row count and order, not merely
that fitting succeeds. Supplying full history is safe here only because each feature lookup uses an
observation at or before its own prediction origin; future outcomes are used for training labels,
never as features.

The litmus test for any Layer-2 aligner you write:

- Does `transform` call `.drop_nulls()` / `.dropna()` / `.filter()` on data the pipeline itself
  produced? → **forbidden** (the wrapper-NaN-filter pattern; see `SKILL.md` S5). Rewrite as a JOIN.
- Does the inner-join shape mean no row-filtering is needed? → correct.
- Does `transform` return `{"X": <grid>, "y": None}` at predict time, with no shift/drop logic? →
  correct.

Naive _load → featurize → split_ looks green under CV because each fold only sees in-fold history. A
lag computed on a test fold is NaN at the fold start, so the model either eats garbage or the
pipeline drops rows (`len(predictions) < n_predict_grid_rows`). Mark X on the predict grid and pass
the **full** history DataOp into Layer 3 so joins are not fold-local.

Calendar / holiday features take only the predict grid.

**Skip this pattern** for IID flat tables (per-row math, no lags/joins) and when every predict-time
row already carries its features. Smoke still asserts row count; the diagnostic matters for
cross-row graphs.

History is a separate, unsplit source, but **not unrestricted future information**. Every feature
lookup must enforce what was available when that prediction would be made, including publication
lags. Fit-time transformations may learn only from training rows. The prediction grid itself
contains only requested rows; do not prepend buffer rows to disguise a row-count failure.

The smoke test fits on a real training slice and predicts a disjoint grid using a fresh binding. It
asserts exactly one output per requested grid row, including cold-start rows. If the pipeline cannot
produce those outputs under the agreed deployment conditions, fix the pipeline or discuss the
unsupported design; do not shrink the expected count.

The complete raw history source can still be bound when available in deployment. The ban on a
pre-history buffer means the prediction grid is not padded; it does not license missing-data
fabrication or future leakage in the history source.
