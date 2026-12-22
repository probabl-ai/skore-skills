# ruff: noqa: F821

# %% [markdown]
# ## Second-frame drift
#
# Null rates and medians on columns shared with a second table.
# Not a holdout split.

# %%
other = TABLES["<OTHER_SLUG>"]
rows = []
for col in [c for c in FRAME.columns if c in other.columns]:
    row = {
        "column": col,
        "null_rate": float(FRAME[col].isna().mean()) if len(FRAME) else None,
        "other_null_rate": float(other[col].isna().mean()) if len(other) else None,
    }
    if pd.api.types.is_numeric_dtype(FRAME[col]) and pd.api.types.is_numeric_dtype(other[col]):
        row["median"] = _number(FRAME[col].median())
        row["other_median"] = _number(other[col].median())
    rows.append(row)
drift_summary = pd.DataFrame(rows)
drift_summary
