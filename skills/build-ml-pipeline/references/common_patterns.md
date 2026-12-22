# Common patterns — full catalogue

Recurring shapes of a complex pipeline expressed within the skrub DataOps graph. SKILL.md has the
one-line summaries; this file has the worked patterns. Look up exact symbols with Python inspection
in a cell — the patterns tell you _which_ shape applies, not the precise signature.

## 1. Heterogeneous columns (skrub answer to `ColumnTransformer`)

Use skrub column selectors with the `cols=` argument of `.skb.apply` to apply a transformer to a
column subset. One `.skb.apply(...)` per group (numeric / string / categorical) instead of building
a `ColumnTransformer`.

```python
from skrub import selectors as s

X = X.skb.apply(StandardScaler(), cols=s.numeric())
X = X.skb.apply(OneHotEncoder(handle_unknown="ignore"), cols=s.categorical())
X = X.skb.apply(TextEncoder(), cols=s.string())
```

The DataOps graph composes these into a deterministic chain. `ColumnTransformer` works too but loses
the readable top-to-bottom shape.

## 2. Default starting point for tabular data

Reach for `skrub.tabular_pipeline(...)` (or `TableVectorizer` + estimator) **first**. Specialize
column-by-column only when the default is insufficient.

```python
import skrub
from sklearn.ensemble import RandomForestRegressor

predictions = X.skb.apply(skrub.tabular_pipeline(), y=y)
# or, with an explicit predictor:
X_vec = X.skb.apply(skrub.TableVectorizer())
predictions = X_vec.skb.apply(RandomForestRegressor(), y=y)
```

## 3. Multi-table inputs

Declare each input table as its own `skrub.var(...)`. Join with skrub's `Joiner` / `AggJoiner` /
`MultiAggJoiner` via `.skb.apply(...)`. The graph holds the join plan deterministically across train
and test.

```python
orders = skrub.var("orders")
products = skrub.var("products")
customers = skrub.var("customers")

X = orders.drop(["order_id", "label"], strict=False).skb.mark_as_X()
y = orders["label"].skb.mark_as_y()
joined = X.skb.apply(
    skrub.Joiner(products, key="product_id"),
)
joined = joined.skb.apply(
    skrub.AggJoiner(customers, key="customer_id", operations=["mean", "count"]),
)
```

## 4. Meta-estimator at the tail

`StackingClassifier`, `CalibratedClassifierCV`, `TransformedTargetRegressor`, etc., are regular
sklearn estimators — wrap your predictor first, then attach the wrapped object with `.skb.apply` as
the final step.

```python
from sklearn.calibration import CalibratedClassifierCV
from sklearn.linear_model import LogisticRegression

inner = LogisticRegression()
calibrated = CalibratedClassifierCV(inner, method="isotonic", cv=5)

predictions = X.skb.apply(calibrated, y=y)
```

Tuning is outside this bundle. Do not add hyperparameter search, calibration, or stacking unless the
approved Method requires it.

## 6. Custom sklearn transformer

Author one **only when** (a) no built-in fits and (b) the operation is stateful. The class line is
the mixin, then `BaseEstimator`, as in the example below. That order matters.
`class QuantileRankEncoder(BaseEstimator, TransformerMixin)` is wrong:
`BaseEstimator.__sklearn_tags__` is found before the mixin and does not call through, so the mixin's
tags never apply. Implement `fit(self, X, y=None)` to learn state and `transform(self, X)` to apply
it; add `get_feature_names_out` if downstream consumers need feature names.

For a stateless op, write a function and use `.skb.apply_func` — don't author a transformer.

```python
import numpy as np
import polars as pl
from sklearn.base import BaseEstimator, TransformerMixin

class QuantileRankEncoder(TransformerMixin, BaseEstimator):
    """Encode numeric columns by their training-set quantile rank."""

    def __init__(self, n_bins: int = 100):
        self.n_bins = n_bins

    def fit(self, X, y=None):
        self.quantiles_ = {
            col: np.quantile(X[col], np.linspace(0, 1, self.n_bins + 1))
            for col in X.columns
        }
        return self

    def transform(self, X):
        return X.with_columns(
            pl.Series(col, np.searchsorted(q, X[col].to_numpy()) / self.n_bins)
            for col, q in self.quantiles_.items()
        )

    def get_feature_names_out(self, input_features=None):
        return np.asarray(input_features)
```

Attach via `.skb.apply(QuantileRankEncoder(), cols=s.numeric())`.

## 7. Custom sklearn predictor

Author one **only when** no built-in estimator fits. Same base order as the transformer: the mixin,
then `BaseEstimator`. The mixin is the first base.

```python
import numpy as np
from sklearn.base import BaseEstimator, RegressorMixin

class MeanRegressor(RegressorMixin, BaseEstimator):
    def fit(self, X, y):
        self.mean_ = float(np.mean(np.asarray(y)))
        return self

    def predict(self, X):
        return np.full(len(X), self.mean_)
```

Classification is `ClassifierMixin, BaseEstimator`, mixin first.
`class MeanRegressor(BaseEstimator, RegressorMixin)` is the wrong order.
`class MeanRegressor(BaseEstimator)` drops the mixin. `BaseEstimator` before the mixin hides it:
method resolution finds `BaseEstimator.__sklearn_tags__` first, and that method does not call
through, so `estimator_type` stays unset. `BaseEstimator` alone has no `score`.

Implement `fit` and `predict`. The mixin supplies `score`. skrub exposes `SkrubLearner.score` only
when the applied estimator has `score`. skore copies each `with_scoring` name into `summarize()`
through that method. The mixin's own R² or accuracy is not the row: skrub routes `learner.score()`
to the scoring node.

Attach with `.skb.apply(MeanRegressor(), y=y)`.

## 8. Multi-output regression

`translation.task` `multioutput-regression` names every output in `translation.targets`. Mark that
matrix as `y`. A native multi-output regressor fits the matrix in one estimator and can use
correlation among the outputs. `MultiOutputRegressor` fits one independent estimator per output when
the base regressor cannot.

```python
from sklearn.ensemble import RandomForestRegressor
from sklearn.multioutput import MultiOutputRegressor
from sklearn.linear_model import ElasticNet

TARGET_COLS = ["load", "temp"]
X = data.drop(TARGET_COLS, strict=False).skb.mark_as_X()
y = data[TARGET_COLS].skb.mark_as_y()

native = X.skb.apply(RandomForestRegressor(random_state=0), y=y)
wrapped = X.skb.apply(
    MultiOutputRegressor(ElasticNet()),
    y=y,
)
```

Confirm the estimator and, when used, `MultiOutputRegressor` with Python inspection. Do not wrap an
estimator that already accepts a two-dimensional `y`. Do not use `MultiOutputClassifier`. The scalar
comparison metric uses `multioutput="uniform_average"` unless the user named another aggregation;
skore still reports each output.

## When the pattern you need isn't here

Use a cell to explore the skrub surface (`dir(skrub)`, `dir(some_node.skb)`, `help`). Do not
install packages.

## Run example — IID

This runnable example declares the approved dummy baseline and three IID folds. Bind raw tables
from the data files; do not fit in the source cell.

```python
import skrub
from sklearn.dummy import DummyRegressor
from sklearn.model_selection import KFold


def build_learner():
    table = skrub.var("table")
    X = table.drop(["target"], strict=False).skb.mark_as_X(
        cv=KFold(n_splits=3, shuffle=True, random_state=0)
    )
    y = table["target"].skb.mark_as_y()
    features = X.skb.apply(skrub.TableVectorizer())
    predictions = features.skb.apply(DummyRegressor(), y=y)
    return predictions.skb.make_learner()
```

## Run example — multi-output

Preserve the approved target order and remove both targets from prediction inputs. Evaluation still
needs the agreed aggregate scorer and the per-output metrics.

```python
import skrub
from sklearn.dummy import DummyRegressor
from sklearn.model_selection import KFold


def build_multioutput_learner():
    table = skrub.var("table")
    targets = ["load", "temp"]
    X = table.drop(targets, strict=False).skb.mark_as_X(
        cv=KFold(n_splits=3, shuffle=True, random_state=0)
    )
    y = table[targets].skb.mark_as_y()
    features = X.skb.apply(skrub.TableVectorizer())
    predictions = features.skb.apply(DummyRegressor(), y=y)
    return predictions.skb.make_learner()
```
