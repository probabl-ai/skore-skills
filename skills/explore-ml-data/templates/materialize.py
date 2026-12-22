"""The first EDA cell, run with `sk cell add --run`.

Before this code, set TARGETS (confirmed columns; [] when there is no target),
TASKS (parallel list of "classification" | "regression"), and FAMILIES:
(slug, frame) pairs of pandas DataFrames loaded from the data files (a Polars frame is converted
below, which needs pyarrow). The
first family holds every target when any exist. Run the matching cell
templates after this one, each as its own cell: the kernel keeps FRAME, TABLES,
and the helpers between cells.
"""

# ruff: noqa: F401, F821

import json
import math
import sys

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
import skrub


def _pandas(frame):
    # Polars is optional: convert only when the data already is Polars.
    if "polars" in sys.modules and isinstance(frame, sys.modules["polars"].DataFrame):
        return frame.to_pandas()
    return frame


FAMILIES = [(slug, _pandas(frame)) for slug, frame in FAMILIES]
TABLES = dict(FAMILIES)


def _number(value):
    if value is None:
        return None
    value = float(value)
    return None if math.isnan(value) else value


def _pearson(frame, left, right):
    pair = frame[[left, right]].dropna()
    if len(pair) < 2:
        return None
    return _number(pair[left].corr(pair[right]))


# %% [markdown]
# ## Table overview
#
# Column types, missingness, cardinality, and pairwise associations,
# plus exact duplicate rows. Cleaning belongs in the pipeline, not by
# dropping rows here.

# %%
FRAME = None
table_rows = []
for slug, frame in FAMILIES:
    display(skrub.TableReport(frame, title=slug, verbose=0))
    n_duplicates = int(frame.duplicated().sum())
    holds_targets = all(column in frame.columns for column in TARGETS)
    table_rows.append(
        {
            "slug": slug,
            "n_rows": len(frame),
            "n_columns": frame.shape[1],
            "n_duplicate_rows": n_duplicates,
            "duplicate_rate": n_duplicates / len(frame) if len(frame) else 0.0,
            "has_target": bool(TARGETS) and holds_targets,
        }
    )
    if FRAME is None and holds_targets:
        FRAME = frame
if FRAME is None:
    FRAME = FAMILIES[0][1]

# %% [markdown]
# ## Targets and leakage candidates
#
# Each target's balance or scale, its strongest numeric correlates, and
# flags only — not a train/test split. Sibling targets are not features.

# %%
present = [column for column in TARGETS if column in FRAME.columns]
features = FRAME.drop(columns=present)
numeric_features = features.select_dtypes("number").columns.tolist()
target_rows = []
for column, task in zip(TARGETS, TASKS, strict=True):
    if column not in FRAME.columns:
        continue
    series = FRAME[column]
    observed = series.dropna()
    record = {
        "column": column,
        "task": task,
        "missing_count": int(series.isna().sum()),
        "missing_rate": float(series.isna().mean()) if len(series) else 0.0,
        "skew": None,
        "scale": None,
        "n_classes": None,
        "class_counts": None,
        "feature_target_corr": [],
        "leakage_flags": [],
    }
    if task == "classification":
        counts = series.value_counts()
        record["n_classes"] = len(counts)
        # The ten largest classes keep the facts line inside the returned output.
        record["class_counts"] = {
            str(value): int(count) for value, count in counts.head(10).items()
        }
    if (pd.api.types.is_numeric_dtype(series) or pd.api.types.is_bool_dtype(series)) and len(
        observed
    ):
        values = observed.astype(float)
        several = len(values) > 1
        record["skew"] = _number(values.skew()) if several else None
        record["scale"] = {
            "min": _number(values.min()),
            "max": _number(values.max()),
            "mean": _number(values.mean()),
            "std": _number(values.std()) if several else None,
        }
        correlations = []
        for feature in numeric_features:
            value = _pearson(FRAME, feature, column)
            if value is not None:
                correlations.append({"column": feature, "abs_pearson": abs(value)})
        correlations.sort(key=lambda row: row["abs_pearson"], reverse=True)
        record["feature_target_corr"] = correlations[:20]
        record["leakage_flags"] = [
            f"{row['column']} abs(Pearson) vs {column} = {row['abs_pearson']:.3f}"
            for row in record["feature_target_corr"]
            if row["abs_pearson"] >= 0.99
        ]
    if task == "classification" and features.shape[1]:
        rates = features.isna().groupby(FRAME[column], sort=False).mean()
        for feature in features.columns:
            rate = rates[feature]
            if rate.max() - rate.min() >= 0.5:
                low, high = rate.idxmin(), rate.idxmax()
                record["leakage_flags"].append(
                    f"{feature} null rate differs by class: "
                    f"{low}={rate[low]:.2f}, {high}={rate[high]:.2f}"
                )
    target_rows.append(record)

numeric_targets = [column for column in present if pd.api.types.is_numeric_dtype(FRAME[column])]
target_target_corr = []
for index, left in enumerate(numeric_targets):
    for right in numeric_targets[index + 1 :]:
        value = _pearson(FRAME, left, right)
        if value is not None:
            target_target_corr.append({"left": left, "right": right, "pearson": value})

# One compact line: the run returns only the end of long output.
facts = {
    "tables": table_rows,
    "targets": target_rows,
    "complete_target_rows": (len(FRAME[present].dropna()) if present else None),
    "target_target_corr": target_target_corr,
}
print("EDA facts:", json.dumps(facts, separators=(",", ":"), default=str))
