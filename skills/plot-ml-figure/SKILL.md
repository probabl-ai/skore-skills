---
name: plot-ml-figure
description: >
  Pick pandas, seaborn, plotly, or matplotlib before writing figure code.
  Trigger when explore-ml-data, evaluate-ml-pipeline, or audit-ml-pipeline is
  about to save or display a chart, or when the user asks for a plot. Not a
  session owner. Not for skore/sklearn Display plots that already exist on a
  report.

  HOW TO USE: first match on the tree (owned plot, interactive HTML,
  seaborn statistical, pandas chart, else matplotlib). In a cell: display the
  figure so the output carries it, then close it.
  Convert polars to pandas at a plot boundary requiring it. Missing lib → `sk-env`, else stop.
  Confirm symbols with Python inspection.
metadata:
  role: helper
  modelTier: small
---

# Plot ML Figure

Worker. Callers own the turn. Run every plot with `sk cell add --run`.

Read `references/when.md`.

## Sequence

1. If a **skore report** or **sklearn Display** already plots this,
   use it. Stop.
2. If **interactivity** (hover, zoom, pan) is the requirement:
   Plotly Express. End the cell with `fig` so the
   cell output holds the interactive figure. The caller
   references that cell in **its** markdown beside the implication.
   Do not add kaleido unless the user asked to export a static
   image. No Dash.
3. If the plot is **statistical** on a tidy DataFrame (distribution,
   categorical compare, relationship, heatmap, pairplot, facet):
   seaborn figure-level
   ( `displot`, `relplot`, `catplot`, `pairplot`, `heatmap` via
   `FacetGrid` / axes only if already on a grid). Not a
   `plt.subplots` loop and not a `for` over columns with a
   trailing `g`. One figure-level call;
   facet with `col=` / `col_wrap`. Display the grid's `.figure`, then `plt.close(g.figure)`.
4. If it is a **simple** Series/DataFrame `bar` / `line` / `hist` /
   `area` from the index or a few columns, no statistical overlay:
   `df.plot(...)` when the input is already pandas.
   Display `ax.figure`, then `plt.close(ax.figure)`.
5. Else **matplotlib**. Last resort. Display the figure, then close it.

Run in a cell (`sk cell add --run`; if the result is `running`, poll
`sk cell output <id> --wait 60` and never add the cell again). The kernel records the
displayed figure in the cell output. Display it with
`display(figure)` (a Matplotlib figure, not a seaborn
grid), then close it. The caller names the cell that holds the
figure.

Pass Polars directly to Plotly Express. seaborn 0.13 reads Polars only through an interchange
protocol that recent Polars no longer has: convert the selected columns with `.to_pandas()` (needs
`pyarrow`) at that plot boundary, and only there. Otherwise pass selected arrays.
Missing import → load `sk-env` if available to add it after the user agrees; otherwise name the package and stop.
Use `sk kernel probe` or `sk kernel inspect` (not a cell) before new symbols.

Missing this skill from a caller → that caller one-line skips and
still follows this tree.

## Stop conditions

- Do not write a long matplotlib script for a hist, box, or bar
  of a Series.
- Do not load `choose-python-library` for matplotlib vs seaborn
  vs plotly.
- Do not `pixi add` / `uv add` / `env add`.
- Do not `plt.close` a figure before displaying it.
