---
name: manage-ml-backlog
description: >
  Manage the skore project journal's backlog, ideas, and post-run experiment
  notes through the skore-skills CLI. Pick a backlog row with `experiment
  start`, record outcomes in `experiment.notes`, abandon or release running
  experiments, drop `backlog` rows, promote `aside` ideas to `backlog`, or
  discard them. When the
  backlog is empty, ask the user to pick an `aside` idea or suggest one.
  Trigger after audit, when a run finishes, when the user asks what to try
  next, to triage ideas, to drop a backlog item, to abandon or release a
  running experiment, or when
  model-ml-pipeline routes its Backlog choice here.
metadata:
  modelTier: medium
---

# Manage ML Backlog

Cadence and upkeep over the skore project journal. Do not own setup,
exploratory data analysis, build, smoke, evaluate, or audit
methodology.

## Human-facing prose

Details: `setup-workspace` `references/human_facing_prose.md`.
Experiment notes and questions describe **this** experiment's outcome
— not the skills framework, the CLI, or the command that produced an
output. Questions and replies use data-science language — not skill
ids, `G-*` names, or the wrapper CLI. `<!-- results-embed: … -->` is
a site marker.

## Concurrency & conflicts

Every write passes `--version <V>` from the latest read
(`experiment show`, `experiment list`, or `model choices`). The CLI
requires it everywhere except `experiment create` (no version yet).
If a write exits with `conflict`:
- `already_running` on `experiment start`: tell the user someone else
  is already running that experiment and propose another backlog row.
- `stale_version` on notes: re-read with `experiment show --name
  <name>` and show the user the updated notes before continuing.
- `stale_version` on status (`promote` / `decide` / `abandon` /
  `release`): re-read and proceed only if the user's intent still
  applies.

## Model-entry selection mode

When `model-ml-pipeline` calls with the `backlog` array from
`python -m skore_skills model choices`:

1. When the user has not named a backlog experiment, present exactly
   those rows in returned order (`name`, `question`, `source`) and
   **AskUserQuestion** for one pick. One row, or a message that
   already names a backlog experiment, is the pick: do not ask again.
   Carry each row's question and source as option context, and say in
   2–4 lines what the pick authorizes (design notes to approve) and
   what it does not (no model code yet). Do not rescan into a
   different menu and do not fabricate a backlog row.
2. Claim the picked row so nobody else designs or runs it in
   parallel:
   ```bash
   python -m skore_skills experiment start --name <name> --version <V>
   ```
   On `already_running`, tell the user someone else has that row,
   re-read `model choices`, and offer another backlog row. Use the
   `version` returned by `start` for every later write.
3. Read the row's notes with `experiment show --name <name>`. Turn its
   question, source, and notes into a Proposal. Ask only for shaping
   facts none of them state; do not invent a Method from a one-line
   question. Do not ask Yes / No on the proposal.
4. Return that proposal (including the existing notes, to be kept in
   the design, the selected experiment's `name`, and the `version`
   returned by `start`) to `model-ml-pipeline`. Do
   not ask to confirm it. If the user later stops before the run,
   release the row (`experiment release --name <name> --version <V>`).

This mode does not require a report/audit digest and does not run the
record-outcome or idea-upkeep procedures below. Empty Backlog is a
routing error: return to `model-ml-pipeline`; do not fabricate an
experiment.

## Record-outcome mode

Dispatched by `model-ml-pipeline`, `evaluate-ml-pipeline`, or
`audit-ml-pipeline` at end of turn with the experiment `<name>`,
normalized G-REPORT-LOCATOR, optional headline, and G-AUDIT-FINDING.
Audit may have been skipped (`n/a — audit not run`). If omitted, run
`python -m skore_skills loop locator --name <name>` and
`python -m skore_skills audit finding --name <name>` (`stop` →
`n/a — audit not run` / `n/a — audit digest unavailable`). Do not
rephrase either string.

1. Run `python -m skore_skills status` and
   `python -m skore_skills experiment show --name <name>`. Require an
   approved design (`design consent --name <name>` is `proceed`) and
   green smoke evidence before recording a completed run. Note that
   `experiment.run()` already moved the experiment to `history`; its
   `notes` remain editable and versioned.
2. Update `experiment.notes` via
   `python -m skore_skills experiment notes --name <name> --version <V> --file <path>`:
   - In `## Status`, fill `Headline result` (from the audit digest or
     user-supplied headline; never invent numbers), `Audit findings`
     (paste G-AUDIT-FINDING verbatim), and `Implication for next
     iteration`. Do not change `Approved by user on`.
   - Insert or replace `## Results` between `## Status` and
     `## Notebooks` from the audit digest text (or
     `scratch/results/<name>/report.txt` when audit was skipped):
     - `### Report overview` (2–4 sentences)
     - `### Checks` (2–4 sentences when `## Checks summary` exists)
     - `### Metrics` (heading only when `## Metrics summary` exists —
       do not transcribe the metric table; site embeds `metrics.html`)
     - One `### <title>` + `<!-- results-embed: <slug> -->` (2–4
       sentences) per extra Display cell appended by audit. Do not
       add `<!-- results-embed: audit -->`.
   - Handle `stale_version` conflict by re-reading `experiment show`,
     showing the new notes, and merging before writing.
3. Return to the caller. Do not open idea triage or run End of turn
   in this mode: the caller owns notebook fill, `site build`,
   `git end-turn`, and the user-facing close.

## Procedure (direct turns)

1. Run `python -m skore_skills status`. If the project locator is
   unset, load `frame-ml-problem` (if installed) to configure local
   vs hub first, and stop.
2. Inspect current experiments with
   `python -m skore_skills experiment list`.
3. **Recording a finished run** (user says "record it" / run finished):
   run Record-outcome steps 1–2 above, then proceed to End of turn.
4. **Dropping, abandoning, or releasing**:
   - **Drop a `backlog` row** (user no longer wants it, including a
     design they stopped): a backlog row cannot be discarded. Require
     a non-blank reason, claim it, then abandon it with the version
     that `start` returned:
     ```bash
     python -m skore_skills experiment start --name <name> --version <V>
     python -m skore_skills experiment abandon --name <name> --reason "<reason>" --version <V-from-start>
     ```
     Say that it now shows in History as abandoned and that its name
     cannot be reused. On `already_running`, someone else has the
     row: do not abandon it.
   - **Abandon** (experiment was started and dropped): require a
     non-blank reason from the user, then run:
     ```bash
     python -m skore_skills experiment abandon --name <name> --reason "<reason>" --version <V>
     ```
     (`notes` are frozen once abandoned; record any final takeaway in
     `notes` beforehand if desired).
   - **Release a stuck `running` row** (on explicit user request, e.g.
     after a crashed agent): run:
     ```bash
     python -m skore_skills experiment release --name <name> --version <V>
     ```
     This returns the row to `backlog`.
5. **Picking what to run next & idea upkeep**:
   - **Backlog has rows (`status == "backlog"`)**: list waiting
     backlog rows (`name`, `question`, `source`) and any `running`
     rows. When the user picks a backlog row to run, claim it with:
     ```bash
     python -m skore_skills experiment start --name <name> --version <V>
     ```
     On `already_running` conflict, tell the user someone else is
     running it and propose another backlog row. Return the picked
     experiment to `model-ml-pipeline` for notes/approval/build.
   - **Backlog is empty**: list `aside` ideas from
     `python -m skore_skills experiment list --status aside`.
     - If `aside` ideas exist, ask the user to choose one to promote
       (or suggest the most promising one based on project goal and
       recent results), or offer to discard ideas no longer worth
       keeping.
     - If no `aside` ideas exist either, say so in one line (do not
       fabricate an experiment) and offer to shape a user idea
       (`shape-user-idea`) or search the literature
       (`search-ml-literature`) when those skills are installed. Do
       not load either skill until the user picks one.
   - **Promoting / discarding / reviving ideas** (every new idea
     starts as `aside`; nothing is deleted):
     - Promote `aside` → `backlog` (notes are optional at promotion):
       ```bash
       python -m skore_skills experiment promote --name <name> --version <V>
       ```
     - Discard `aside` → `discarded`:
       ```bash
       python -m skore_skills experiment decide --name <name> --status discarded --version <V>
       ```
     - Revive `discarded` → `aside`:
       ```bash
       python -m skore_skills experiment decide --name <name> --status aside --version <V>
       ```
     Do not delete any experiment. Do not create design notes or model
     code in this backlog turn unless returning a picked backlog row
     to `model-ml-pipeline`.

## Stop conditions

- Do not design or implement the next experiment in this turn.
- Do not dispatch setup or audit by skill id.
- Do not invent metrics or fabricate backlog rows.
- Do not derive, shorten, or merge G-AUDIT-FINDING with the headline
  metric.
- Do not change `Approved by user on` when recording outcomes.
- Do not parse `scratch/results/<name>/*.html` when writing
  `## Results`; summarize from `audit.md` or `report.txt`.
- Never mark an experiment complete while smoke is red.
- Do not delete experiments; use `decide --status discarded` or
  `abandon --reason`.
- Design approval is owned by `model-ml-pipeline`.

## End of turn

Direct turns reach here. Dispatched record-outcome mode returns before
this section.

If `policy.site` is true and `export-ml-site` is installed, run
`python -m skore_skills site build --if-stale`. Do not run
`notebook convert`. If `site build` errors with `mkdocs-material is
required`, load `add-python-package` for `mkdocs-material` (agent) and
build once more. Name a build error; do not fail the turn.

Run `python -m skore_skills git end-turn --stage backlog`. If JSON
`action` is `invoke`, load `persist-ml-git` only if
`status.skills.persist-ml-git` is true and stop; that skill returns to
triage. Otherwise load `triage-ml-task` only if
`status.skills.triage-ml-task` is true; else stop. Do not run
`git commit` in this skill.
