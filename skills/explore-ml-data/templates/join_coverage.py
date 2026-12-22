# ruff: noqa: F821

# %% [markdown]
# ## Join keys / coverage
#
# Shared keys and coverage between two tables — diagnostic, not a
# modelling table.

# %%
left = FRAME
right = TABLES["<OTHER_SLUG>"]
shared = sorted(set(left.columns) & set(right.columns))
join_key_summary = pd.DataFrame(
    {
        "column": shared,
        "left_dtype": [str(left[c].dtype) for c in shared],
        "right_dtype": [str(right[c].dtype) for c in shared],
        "left_nunique": [left[c].nunique(dropna=False) for c in shared],
        "right_nunique": [right[c].nunique(dropna=False) for c in shared],
        "left_duplicated_key": [len(left) - left[c].nunique(dropna=False) for c in shared],
        "right_duplicated_key": [len(right) - right[c].nunique(dropna=False) for c in shared],
    }
)
join_key_summary

# %%
KEY = "<JOIN_KEY>"
left_set = set(left[KEY].dropna())
right_set = set(right[KEY].dropna())
join_coverage = pd.DataFrame(
    {
        "metric": [
            "left_rows",
            "right_rows",
            "left_only_keys",
            "right_only_keys",
            "shared_keys",
        ],
        "value": [
            len(left),
            len(right),
            len(left_set - right_set),
            len(right_set - left_set),
            len(left_set & right_set),
        ],
    }
)
join_coverage
