# Extra analyses — append cells to the analysis

Recipes, not a second analysis. Run this board only after the user picks **Choose additional
pre-defined option** on the continuation board, or for a named concern. Do not ask extras after the
default pass. Use `sk ask` with `multiSelect`. The question's last line is exactly: Select each
one you want. Write nothing after that line. Only list items that apply and were **not** already in
the user prompt. Picks: run the matching cells, then add a new version of the data analysis note. A static figure
unless the user asked for hover. Load `plot-ml-figure` if available before figure cells. One
figure-level call per figure cell, displayed and then closed; table cells end with their summary
frame. If you keep a figure, reference its cell in the note with a sentence citing numbers from the facts or a summary table.

Do not train/test split. Do not drop or rewrite raw rows. Keep frames in pandas; convert only
selected columns when an API requires NumPy.

## Multivariate / interactions

Lib: seaborn.

A few 2-way views among the bivariate column list, or `sns.pairplot` on at most 6 numeric columns
(target + top associates). Display the figure.

## 2D projection (PCA)

Lib: scikit-learn. UMAP is not installed; say so in one line if the user asks for it.

Numeric columns, median-impute in the cell for the plot only — do not keep an imputed table.
`PCA(n_components=2)`, then `sns.relplot` of the two components colored by the single target when
one is set. Several targets: do not pick an output to color by unless the user named it. Display the figure.
Do not use PCA as a model preprocessor here.

## Hypothesis tests

Lib: scipy.

| Feature     | Target         | Test                                      |
| ----------- | -------------- | ----------------------------------------- |
| numeric     | classification | ANOVA or Kruskal–Wallis via `scipy.stats` |
| categorical | classification | chi-square on a crosstab                  |
| numeric     | regression     | Spearman via `scipy.stats.spearmanr`      |

One row set per confirmed target, using that column's task. Sibling targets are not features. End the cell with
a small p-value table. Interpret as a signal, not a modelling decision. No figure unless you also
add a separate figure cell.

## Subgroup / segment

Ask which grouping column if the user did not name one.

Table cell: group by that column and aggregate `TARGET` for one target, or each of `TARGETS` when
several outputs are confirmed (rate or mean of each). End the cell with that frame. If a facet plot is worth a
sentence in the note, a **second** cell: seaborn figure-level facet.
Otherwise do not add a figure.

## Full time-series

Only if a date or datetime column exists. Lib: statsmodels.

Order the series by its time column first. Table cell: ADF via
`statsmodels.tsa.stattools.adfuller(..., result_object=True)` on each numeric confirmed target, or
on one numeric series when there is no target; end the cell with the statistic table. Figure cell: ACF/PACF via
`statsmodels.graphics.tsaplots`, displayed. Additive seasonal decomposition only when
the series is regular, same split (table vs figure cells).

## Join keys / coverage

Only if two or more confirmed families exist. No extra lib.

Append `templates/join_coverage.py`. Substitute a real `<OTHER_SLUG>` and `<JOIN_KEY>` (a shared
column). Drop the coverage cell if there is no candidate key. If both families have datetime
columns, a further table cell: min/max and overlap of those columns — no empty datetime loop.

Tables end their cell. An in-memory diagnostic join is allowed; do not keep a joined frame, do not
replace `FRAME` with the join, do not add a TableReport on the join. No figure unless it earns a
sentence in the note.

## Domain-specific

Only if those dtypes exist. No extra lib unless needed.

- **Text** (string, high unique count): length describe, empty-string rate as a table cell. If a
  length histogram earns a markdown sentence, a second cell: display it. Otherwise do
  not add a figure.
- **Geo** (lat/lon-like names or values in range): min/max, out-of-range counts as a table. Do not
  call a maps API.
