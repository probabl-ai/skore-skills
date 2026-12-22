# ruff: noqa: F821

# %% [markdown]
# ## Datetime checks
#
# Timestamp span, monotonicity, and duplicate times — not a full
# seasonal decomposition.

# %%
datetime_cols = FRAME.select_dtypes(["datetime", "datetimetz"]).columns.tolist()
datetime_summary = pd.DataFrame(
    [
        {
            "column": c,
            "min": str(FRAME[c].min()),
            "max": str(FRAME[c].max()),
            "monotonic_increasing": bool(FRAME[c].is_monotonic_increasing),
            "n_duplicate_timestamps": int(FRAME[c].duplicated().sum()),
        }
        for c in datetime_cols
    ]
)
datetime_summary

# %%
long = FRAME.melt(id_vars=TARGET, value_vars=datetime_cols, var_name="feature", value_name="when")
g = sns.FacetGrid(long, col="feature", sharex=False, aspect=2)
g.map_dataframe(sns.scatterplot, x="when", y=TARGET, alpha=0.3)
g.figure.autofmt_xdate()
display(g.figure)
plt.close(g.figure)
