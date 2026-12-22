# ruff: noqa: F821

# %% [markdown]
# ## Target distribution
#
# Class counts.

# %%
counts = FRAME[TARGET].value_counts().rename_axis(TARGET).reset_index(name="count")
g = sns.catplot(data=counts, x=TARGET, y="count", kind="bar")
display(g.figure)
plt.close(g.figure)

# %% [markdown]
# ## Feature vs target
#
# A readable subset of features versus the target, not every
# pairwise plot. Cap at 12 columns.

# %%
BIVARIATE_CAP = 12
bivariate_cols = [c for c in FRAME.columns if c != TARGET][:BIVARIATE_CAP]
print("Bivariate columns:", bivariate_cols)

# %%
numeric_bivariate = [c for c in bivariate_cols if pd.api.types.is_numeric_dtype(FRAME[c])]
long = FRAME.melt(
    id_vars=TARGET, value_vars=numeric_bivariate, var_name="feature", value_name="value"
)
g = sns.catplot(
    data=long,
    x=TARGET,
    y="value",
    col="feature",
    col_wrap=4,
    kind="box",
    sharey=False,
)
display(g.figure)
plt.close(g.figure)
