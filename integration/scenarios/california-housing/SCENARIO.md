# California housing journey

This file is the authorized user for one spine in an sk session. Do not
ask again for a choice listed here. If the workspace contradicts a
choice, stop and explain the contradiction. Do not invent a replacement
choice.

## Before the journey

The folder is an sk workspace (`sk init` ran on the materialized seed).
The `ml-experimentation` skills are copied from the checkout at
`{{SKILLS_REPO}}` (`{{SKILLS_REPO_URI}}`) into `.agents/skills/`. The
session preamble defines `project`.

## Exploration

- Run the data analysis on `data/raw/housing.csv`. Do not skip it.
- Target column: `MedHouseVal`. Task: regression.
- One table. Do not ask how to group files.
- When the note is written, close this stage. Do not add a pre-defined
  option, a query, research, or a plot.

## Framing

- Prediction goal: `point_predictions`.
- Deployment: `iid`.
- Horizon, gap, generalize-to, and time role: `n/a`. Every feature is
  known at predict.
- Metric role: `point_error`. Metric: RMSE.
- Baseline: `dummy`. Folds: 5.

## Baseline

- Approve the dummy baseline design.
- Evaluate after a green smoke test. Then close the audit and record
  the result in the project journal.
