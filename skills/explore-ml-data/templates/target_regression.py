# ruff: noqa: F821

# %% [markdown]
# ## Target distribution
#
# Numeric target.

# %%
g = sns.displot(data=FRAME, x=TARGET)
display(g.figure)
plt.close(g.figure)

# %% [markdown]
# ## Feature vs target
#
# A readable subset of features versus the target (numeric Pearson
# when many columns), not every pairwise plot. Cap at 12 columns.

# %%
BIVARIATE_CAP = 12
others = [c for c in FRAME.columns if c != TARGET]
numeric = FRAME[others].select_dtypes("number").columns.tolist()
if len(others) > BIVARIATE_CAP and numeric:
    strength = {c: abs(value) for c in numeric if (value := _pearson(FRAME, c, TARGET)) is not None}
    bivariate_cols = sorted(strength, key=strength.get, reverse=True)[:BIVARIATE_CAP]
else:
    bivariate_cols = others[:BIVARIATE_CAP]
print("Bivariate columns:", bivariate_cols)

# %%
numeric_bivariate = [c for c in bivariate_cols if pd.api.types.is_numeric_dtype(FRAME[c])]
long = FRAME.melt(
    id_vars=TARGET, value_vars=numeric_bivariate, var_name="feature", value_name="value"
)
g = sns.relplot(
    data=long,
    x="value",
    y=TARGET,
    col="feature",
    col_wrap=4,
    alpha=0.4,
    facet_kws={"sharex": False},
)
display(g.figure)
plt.close(g.figure)
