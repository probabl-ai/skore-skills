# ruff: noqa: F821

# %% [markdown]
# ## Target distributions
#
# One numeric output per confirmed column. A later fit can use only
# the rows where every output is present.

# %%
long_targets = FRAME[TARGETS].melt(var_name="target", value_name="value")
g = sns.displot(
    data=long_targets,
    x="value",
    col="target",
    col_wrap=3,
    facet_kws={"sharex": False, "sharey": False},
)
display(g.figure)
plt.close(g.figure)

# %% [markdown]
# ## Feature vs targets
#
# A readable subset of features versus every target. Sibling targets
# stay out of the feature list. Cap at 12 columns, ranked by the
# strongest absolute Pearson with any target. A strong target-vs-target
# correlation describes the problem; it is not a feature to drop.

# %%
BIVARIATE_CAP = 12
others = [c for c in FRAME.columns if c not in TARGETS]
numeric = FRAME[others].select_dtypes("number").columns.tolist()
if len(others) > BIVARIATE_CAP and numeric:
    strength = {}
    for c in numeric:
        values = [
            abs(value) for target in TARGETS if (value := _pearson(FRAME, c, target)) is not None
        ]
        if values:
            strength[c] = max(values)
    bivariate_cols = sorted(strength, key=strength.get, reverse=True)[:BIVARIATE_CAP]
else:
    bivariate_cols = others[:BIVARIATE_CAP]
print("Bivariate columns:", bivariate_cols)

# %%
numeric_bivariate = [c for c in bivariate_cols if pd.api.types.is_numeric_dtype(FRAME[c])]
long = FRAME.melt(
    id_vars=TARGETS, value_vars=numeric_bivariate, var_name="feature", value_name="value"
).melt(
    id_vars=["feature", "value"],
    value_vars=TARGETS,
    var_name="target",
    value_name="target_value",
)
g = sns.relplot(
    data=long,
    x="value",
    y="target_value",
    col="feature",
    row="target",
    alpha=0.4,
    facet_kws={"sharex": False, "sharey": False},
)
display(g.figure)
plt.close(g.figure)
