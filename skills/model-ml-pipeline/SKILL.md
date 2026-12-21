---
name: model-ml-pipeline
description: >
  Require complete problem framing, create the first baseline experiment and
  design notes in the skore project journal for approval, then coordinate
  later choices (EDA proposal, Backlog, discussion), build, smoke testing,
  evaluation, and review. A missing framing or project locator loads
  `frame-ml-problem` and stops. After design notes are approved, coordinate
  build (pytest smoke is a build sub-step), the Evaluate / Modify / Stop
  gate, evaluation (`experiment.run`), and review. Not for a single action
  already owned by evaluate, audit, or smoke debugging.
metadata:
  modelTier: big
---

# Model ML Pipeline

This meta skill owns selection and ordering, not child methodology.
Do not load `smoke-test-ml-pipeline` as a sibling of evaluate.

## Human-facing prose

Details: `setup-workspace` `references/human_facing_prose.md`.
Experiment notes and `#` comments describe **this** experiment — not
the skills framework, the CLI, or the command that produced an output.
Questions, replies, and the close narrative use data-science language
— not skill ids, `G-*` names, or the wrapper CLI. Trailing locator
tokens stay index strings. `<!-- results-embed: … -->` is a site
marker.

## Experiment & design notes

Experiments live in the skore project journal, identified by a
readable slug `<name>` with **no numeric prefix** (e.g. `baseline`,
`target-encoding`, not `01_baseline`). Use
`python -m skore_skills experiment template --name <name> --question "<question>"`
to get the notes template, populate Question, Motivation, Method, and
Risks as science, and store it on the experiment:
- New experiment directly in backlog:
  ```bash
  python -m skore_skills experiment create \
    --name <name> \
    --question "<one-line question>" \
    --status backlog \
    --notes-file scratch/<name>-notes.md
  ```
- Existing backlog row picked from Backlog: update its notes with
  `python -m skore_skills experiment notes --name <name> --version <V> --file scratch/<name>-notes.md`.

Handle `conflict` (`duplicate` name → pick another slug;
`stale_version` → re-read `experiment show`, show updated notes before
continuing). Keep `## Notebooks` with Evaluation then Audit. There is
no "Success criteria" section.

## Entry routing — deterministic

1. Run `python -m skore_skills status`. If `status.setup.pending` is
   non-empty and `status.skills.setup-ml-project` is true, load
   `setup-ml-project` and stop. If `status.setup.env` or
   `status.setup.workspace` is `declined`, stop in one line.
2. **Framing is mandatory.** Run `python -m skore_skills frame show`.
   - Anything other than `proceed` (including `missing_project_locator`
     or `missing_keys`) loads `frame-ml-problem` (if installed) and
     stops. Do not invent modelling decisions, offer model choices, or
     write model code.
   - A `proceed` whose `translation` is null has no splitter
     translation: say so and stop. Do not present a choice list.
3. **Resume beats menu.** If the user names an experiment `<name>`, or
   `status.policy.loop.name` / `status.last_experiment` identifies an
   active experiment (not yet in `history` or `abandoned`), run
   `python -m skore_skills design consent --name <name>`. Treat JSON
   `action` as authoritative:
   - `proceed` → resume that experiment directly; do not ask how to
     start again.
   - `ask` → § Design approval below (render JSON `context` inline per
     § Gate context); do not write code.
   - `stop` → missing design notes: create/populate the notes first;
     abandoned/discarded: explain and do not implement.
4. Otherwise run `python -m skore_skills model choices`. Treat its
   JSON as authoritative (`model_names`, `backlog`, `ideas`,
   `choices`):
   - `action` `stop` / `modeling_decisions_unlocked` → load
     `frame-ml-problem` and stop.
   - If `choices` includes `baseline` and the user did not explicitly
     ask to discuss, propose a pipeline from the EDA, or pick a
     backlog row, take the **Locked baseline** contract below without
     asking a menu first.
   - An explicit discuss, EDA, or backlog request takes that branch
     even when `baseline` is present.
   - Otherwise present `choices[]` in returned order (dropping
     `baseline` from the menu) in one single-choice **AskUserQuestion**:
     - `eda_proposal` → **Propose a pipeline from the EDA**
     - `backlog` → **Pick from the Backlog**
     - `discuss` → **Discuss the next step**
     Carry each choice's JSON `reason` as its description. When
     `backlog` is empty and `ideas` is non-empty, you may note that
     `manage-ml-backlog` can promote an `aside` idea.

## Gate context

Every approval question carries its own context inline: 2–4 lines on
what the answer authorizes, the facts it rests on (`question`,
`source`, `files_touched`, `change`, and up to two `risks` from
`design consent` JSON `context`), and what each option does. After
notes are populated and before **Approve** / **Modify** / **Stop**,
run `python -m skore_skills site build --if-stale` when `policy.site`
is `true`, say the website has been updated, and paste the `file://`
line verbatim. An empty context field means the notes are not ready;
offer to populate them rather than inventing facts.

## Choice contracts

- **Locked baseline (`baseline`).** Create the baseline experiment
  (e.g. `baseline`) in `backlog` with populated design notes from the
  locked baseline, its note, and comparison metric. Present 2–4 lines
  naming the baseline and its note, then only these three options:
  - **Approve** — accept this note
  - **Modify** — change this note
  - **Stop** — leave this note unchanged
- **EDA proposal (`eda_proposal`).** Cite concrete findings from
  `data_analysis/data_analysis.md` and project objective. Restate one
  proposal and **AskUserQuestion**: **Yes** / **No**. On Yes, create
  the experiment in `backlog` with populated notes, then § Design
  approval.
- **Backlog (`backlog`).** Load `manage-ml-backlog` (if installed)
  with the `backlog` rows from `model choices`. When it returns the
  selected row (`name`, `version`) and shaping facts, populate the
  experiment's notes via `experiment notes --name <name> --version <V>`,
  then § Design approval.
- **Discussion (`discuss`).** Agree on what to learn, why now, and
  what changes. Restate and **AskUserQuestion**: **Yes** / **No**. On
  Yes, create the experiment in `backlog` with populated notes, then
  § Design approval.

## Before execution

- For discussion/proposal shaping, emit 1–3 natural sentences saying
  this is LLM discussion over recorded project facts (no fit or CV).
- For an approved implementation, give the four-phase overview:
  local pipeline preparation → small real-data smoke fit/predict →
  optional full-dataset evaluation → review. Leave detailed previews
  to each child skill.

## Design approval

Run `python -m skore_skills design consent --name <name>`.
- `proceed` → already approved; continue to § Approved-design
  implement loop.
- `ask` → render JSON `context` inline (§ Gate context), run
  `site build --if-stale` when `policy.site` is true, then
  **AskUserQuestion**: **Approve** / **Modify** / **Stop**.
  - **Approve** → run
    `python -m skore_skills design approve --name <name> --version <V>`.
    Handle `conflict` (`stale_version`) by re-reading and showing
    updated notes before approving. Re-run `design consent`; code
    starts only on `proceed`.
  - **Modify** → update notes via `experiment notes --name <name>
    --version <V>` and ask this gate again.
  - **Stop** → do not implement.

## Approved-design implement loop

1. Load `build-ml-pipeline` (if installed; else one-line skip). That
   skill loads `smoke-test-ml-pipeline` after `experiments/<name>.py`
   exists and runs `python -m skore_skills smoke run --name <name>`.
   Red smoke stays in build. On green smoke, build writes the unfitted
   Method viewer (`scratch/results/<name>/pipeline.svg` and
   `pipeline/`), runs `site build --if-stale` when `policy.site` is
   true, and runs `python -m skore_skills evaluate consent --name
   <name>` (Evaluate / Modify / Stop).
2. Only if the user chose **Evaluate** and `smoke run` is `proceed`:
   load `evaluate-ml-pipeline` (if installed). It writes
   `experiment.run(...)` in `experiments/<name>.py`, executes
   `scratch/results/<name>/materialize.py` once (moving the experiment
   to `history`), appends initial results to `experiment.notes`, and
   returns JSON `locator`.
3. After a successful dispatched evaluate: run
   `python -m skore_skills review consent --name <name>`.
   - `stop` → missing `scratch/results/<name>/report.html`; name it
     and do not record-outcome.
   - `audit` or `proceed` → load `review-ml-experiment` (if installed).
     It runs `audit-ml-pipeline` (creating check ideas) and adds
     design-gap ideas, returning digest, G-AUDIT-FINDING, locator, and
     created idea names. Then § Close.
   - Missing review skill → one-line skip and run § Close with
     `n/a — audit not run`.

## Stop conditions

- Pending setup → load `setup-ml-project`.
- Incomplete framing or unset locator → load `frame-ml-problem`.
- Require `design consent --name <name>` `proceed` before model code.
- Preserve identical `<name>` across project experiment,
  `experiments/<name>.py`, `tests/smoke/test_<name>.py`, and
  `audit/<name>.py` (no `NN_` prefix).
- Do not replace skrub DataOps with bare sklearn Pipeline.
- Do not mark an experiment complete while smoke is red.
- Do not load evaluate before the user answers Evaluate on
  `evaluate consent --name <name>`.
- Do not load `smoke-test-ml-pipeline` or `audit-ml-pipeline` directly
  from this dispatcher.

## Close

Reached after review returns, a missing review skill, or red smoke.
Run in order:

1. `python -m skore_skills loop notebooks --name <name>`. On
   `convert`, run `python -m skore_skills notebook fill <source>`
   (`--html` when `html` is true) for every listed `experiments/` or
   `audit/` file and re-run step 1 until `skip`.
2. Load `manage-ml-backlog` in **record-outcome mode** (if installed),
   passing `<name>`, locator, optional headline, and G-AUDIT-FINDING
   so it updates `experiment.notes` with audit findings, `## Results`,
   and next-iteration implication. Skip on red smoke.
3. When `policy.site` is true and `export-ml-site` is installed, run
   `python -m skore_skills site build --if-stale`.
4. User-facing close: 2–6 sentences grounded in the audit digest
   (or `report.txt`), paste the `file://` line verbatim when site
   built, propose idea upkeep if ideas were created, then trailing
   G-REPORT-LOCATOR and G-AUDIT-FINDING.
5. `python -m skore_skills git end-turn --stage implement`. Load
   `persist-ml-git` if `invoke`, else `triage-ml-task` if installed.
   Never run `git commit` here.
