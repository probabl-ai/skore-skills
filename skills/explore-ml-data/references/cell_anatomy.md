# Explore ML Data — Run anatomy

A few cells, run in order, are both the analysis and the record a person can reopen. SKILL.md is the
procedure; this file is the shape of the cells.

## The cells

`templates/materialize.py` comes first. Before its code, set `TARGETS`, `TASKS`, and
`FAMILIES`. It defines `TABLES` (slug → frame), `FRAME` (the family that holds every target, else
the first), and the `_number` / `_pearson` helpers the cell templates reuse. It shows each
family's TableReport (column statistics, associations, and the first and last rows). It prints one `EDA facts:` line of JSON: `tables[]`,
`targets` with one entry per confirmed column, `complete_target_rows`, and `target_target_corr`. A
single target is a one-item `targets` list. There is no scalar `target` or `task` field. Parse the
JSON with `.get(...)`; TableReport keys drift.

Then run only the cell templates that apply, edited to this data, each as its own cell:

- One target: `templates/target_regression.py` or `templates/target_classification.py`, with
  `TARGET` set.
- Two or more regression targets: `templates/target_multioutput_regression.py` once, with `TARGETS`.
- Several classification columns, or a mix: no target snippet.
- Date or datetime columns: `templates/datetime.py` per family. For another family, copy the summary
  cell with `TABLES["<slug>"]` in place of `FRAME`. Keep the figure cell only on the target family
  and only when there is exactly one numeric target.
- Two families that share column names: `templates/drift.py`. Disjoint schemas: none.
- Join coverage (`templates/join_coverage.py`) is Keep exploring only.
- No numeric feature: omit the bivariate figure cell.

A template's `# %%` markers split it into cells, and its `# %% [markdown]` blocks go into markdown
cells (`sk cell add --markdown`). They describe **this dataset's analysis**, not the skill or the
tool. Authoring hints (which template to run, when to omit drift) stay in SKILL.md and this file —
never as `#` procedure in a cell. Do not leave `if TARGET` / `if TASK` / `OTHER = None` / empty
datetime loops / “skip this cell” in a cell.

## Cells

Table cells end with a small summary frame. Do not print TableReport dicts or `report.json()`, or
repeat analyses TableReport already covers (dtypes, missingness, cardinality, univariate histograms,
pairwise associations, an `sns.heatmap` of a correlation matrix). Do not add unique-ratio
(`n_unique()/n`) or column-dict cells.

Load `plot-ml-figure` before figure cells. Prefer seaborn figure-level (`displot`, `relplot`,
`catplot`, `pairplot`), passing the pandas frame. One target uses one faceted grid
(`bivariate_grid`). Multi-output regression uses `target_distributions` and
`bivariate_targets`. One figure-level call per cell; facet with `col=` / `col_wrap` instead of
looping. A date or datetime axis uses `sns.FacetGrid(...).map_dataframe(sns.scatterplot, ...)`, as
`templates/datetime.py` does: `relplot` can fail on temporal columns. Display the grid's
`.figure`, then `plt.close(g.figure)`. A Plotly figure ends its cell.

## The data analysis note

Author it from the printed facts and summary tables. Inputs lists each data file's path and family, the
targets, and any sample. The glance section names one table report per family and nothing else — no
bullets restating the report. Every figure is referenced in Modelling implications by cell id,
beside a sentence that cites numbers from the facts or a summary table. If a figure earns no such
sentence, delete its cell — no orphan figures. Markdown cannot embed the reports or figures; name
their cells, and the user reads them in the timeline.

Extra cells after the user picks extras: `references/extra_analyses.md`.

## Substitutions

| Name           | Where                                                                                   |
| -------------- | --------------------------------------------------------------------------------------- |
| `TARGETS`      | confirmed target columns; `[]` when there is no target                                  |
| `TASKS`        | list parallel to `TARGETS`: `classification` \| `regression`                            |
| `FAMILIES`     | `(slug, frame)` pairs; pandas loads from the data files, shards joined with `pd.concat` |
| `<slug>`       | Python identifier; names the family                                                     |
| `TARGET`       | the column, when exactly one target exists                                              |
| `<OTHER_SLUG>` | `templates/drift.py` and `templates/join_coverage.py`                                   |
| `<JOIN_KEY>`   | `templates/join_coverage.py` (Keep exploring only)                                      |
