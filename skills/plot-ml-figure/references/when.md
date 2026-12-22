# When to use which plotting API

First match in `SKILL.md` wins. One-liners, not a gallery.

## Owned (do not reimplement)

skore report accessors and sklearn `*Display` objects (confusion
matrix, ROC, calibration, residual). Evaluate and audit own those.

## Plotly Express

Interactive (hover, zoom, pan). End the cell with the figure; the
cell output keeps it. Pass the selected Polars frame directly.

```python
fig = px.scatter(df, x="a", y="b", hover_data=["id"])
fig
```

The caller references that cell beside its interpretation.

## seaborn

Tidy DataFrame. Statistical or faceted. Prefer figure-level.
Pass `df.select(...).to_pandas()`: seaborn 0.13 does not read recent Polars frames. Convert only
the selected columns.

```python
g = sns.displot(data=df, x="age", hue="target")
display(g.figure)
plt.close(g.figure)
```

```python
g = sns.catplot(data=df, x="target", y="income", kind="box")
display(g.figure)
plt.close(g.figure)
```

```python
g = sns.relplot(data=df, x="a", y="b", hue="target", alpha=0.4)
display(g.figure)
plt.close(g.figure)
```

Use `matplotlib.pyplot` only to close these figures after display.
When the caller is explore, a correlation heatmap is TableReport’s
job — do not `sns.heatmap` the association matrix.
`relplot` fails on Polars date or datetime columns: facet those with
`sns.FacetGrid(df, col=...)` and
`g.map_dataframe(sns.scatterplot, x=..., y=...)`.
One figure-level call. Facet with `col=` /
`col_wrap` instead of a `for` over columns — a bare `g` inside a
loop does not save a figure.

## pandas `DataFrame.plot`

Simple bar / line / hist / area from an existing pandas Series or a few columns.

```python
ax = counts.plot(kind="bar", title="class counts")
display(ax.figure)
plt.close(ax.figure)
```

## matplotlib

Custom layout, annotations seaborn hides, non-tidy geometry.
`display(fig)` then `plt.close(fig)`.
Display before closing, or the cell output stays empty.
