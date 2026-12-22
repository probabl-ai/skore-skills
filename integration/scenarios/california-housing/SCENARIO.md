# California housing journey

This file is the authorized user for one unattended spine. Do not ask
again for a choice listed here. If the workspace contradicts a choice,
stop and explain the contradiction. Do not invent a replacement choice.

Manual turns and forks remain available for branch tests. This file is
only the spine.

## Before the journey

The runner has already loaded the `ml-experimentation` skills from the
checkout at `{{SKILLS_REPO}}` and supplied that checkout's
`skore_skills` on `PYTHONPATH`.

- Start with `skill("setup-ml-project")`. Use `skill("<id>")` for every
  later skill handoff.
- Never read a workflow `SKILL.md` directly. Do not search or install
  public skills, create `.agents/skills`, run `npx skills`, invoke
  `find-skills`, or reload resources.
- If `skill("setup-ml-project")` is unavailable, stop immediately and
  report: `pi install npm:@probabl/pi-skore` is required. Do not continue
  by reading skill files directly.
- After pixi is initialized, add this checkout as the editable
  `skore-skills` dependency:

  ```bash
  pixi add --pypi --editable "skore-skills @ {{SKILLS_REPO_URI}}"
  ```

  If `env add-skore` later replaces it with a published build, run this
  editable add again before continuing.

## Setup

- Keep all four pieces selected: Python environment, workspace layout,
  editable install, and Git.
- Environment manager: pixi.
- Manage the Python environment: yes.
- Python import name: `housing`.
- Automatic commits: off.

## Exploration

- Run the data analysis. Do not skip it.
- Tabular library: pandas. Install skrub, matplotlib, and seaborn
  when they are missing.
- Target column: `MedHouseVal`. Task: regression.
- One table: `data/raw/housing.csv`. Do not ask how to group files.
- When the analysis is written, close this stage. That choice is
  already made: do not ask again, and do not add a pre-defined
  option, a query, automatic exploration, or a plot.

## Framing

- Frame from `DATA.md` and the written data analysis. Do not
  explore again.
- Store the skore project locally (`skore_mode: local`, project name
  `housing`, workspace `reports`).
- Prediction goal: `point_predictions`.
- Deployment: `iid`.
- Known at predict: `n/a`. (Horizon, gap, generalize-to, and time role
  do not apply and are stored as `null`.)
- Metric role: `point_error`.
- Metric: `RMSE`.
- Baseline: `dummy`.
- Baseline note: mean house value.
- Folds: `2`.
- Those answers complete framing and create the baseline experiment
  with its design notes. Do not ask to confirm them, and do not ask
  whether to build that baseline.

## Baseline

- Approve the design notes.
- Evaluate the baseline.
- Review the result.
- When the audit digest is ready, close the audit. That choice is
  already made: do not ask again, and do not add an additional
  report view, a custom query, or a custom plot.

## Backlog and next experiment

- Promote the first `aside` idea into the backlog.
- Leave every other `aside` idea aside.
- Take that promoted backlog experiment as the next experiment.
- Approve its design notes. Do not ask to confirm the proposal.
- Build and smoke-test that second experiment.
- Stop before evaluating the second experiment.
