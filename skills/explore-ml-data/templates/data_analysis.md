# Exploratory data analysis — <dataset name>

## Inputs

| File     | Family   |
| -------- | -------- |
| `<path>` | `<slug>` |

Targets: each confirmed column and its task, or no target yet. Cells: `<first cell id>` to
`<last cell id>`. State any row or column sample and its size here.

## Dataset at a glance

- Cell `<id>` — the table report for `<slug>`.

## Modelling implications

Translate TableReport **and** the printed facts (duplicates, each target's balance/skew,
feature-vs-target, target-vs-target, leakage flags) into _candidate_ modelling choices (splitter,
metric, leakage risk). The owning gates make the picks. Reference every figure here by
cell id — cell `<id>` (target distribution) — beside a sentence that cites
numbers from the analysis. If a figure earns no such sentence, delete its cell. Glance stays
TableReport-only.

## Open questions

Domain ambiguities to confirm before modelling (why duplicates exist, whether a near-perfect
correlate is leakage, a capped target).
