---
name: frame-ml-problem
description: >
  Record the skore project locator (local or hub), objective, context, and
  modelling decisions (prediction goal, deployment setting, metric, baseline,
  and fold count) before any model code. Ask every missing decision in one
  turn from `frame show`, and write answered values with `frame set --version
  <V>` (which stores `null` for inapplicable fields). Does not write Python,
  estimator hyperparameters, or splitter constructors.

  TRIGGER when the user asks which metric to compare on, how new rows should
  be split, which baseline to use, says a problem constraint changed, or
  before the first journal write when no project locator is recorded. Not when
  they ask to run evaluation or CV.

  HOW TO USE: run `python -m skore_skills frame show`. If
  `missing_project_locator`, configure local vs hub in `.skore` first. Read
  each reference named in `questions` once, ask every key in `missing` in one
  message, write via `frame set --version <V>`, and handle version conflicts
  by re-reading and showing what changed.
metadata:
  modelTier: medium
---

# Frame ML Problem

Record the project locator and the modelling decisions in the skore
project journal. The modelling decisions are the contract. This skill
does not declare a learner and does not evaluate one.

## Human-facing prose

Details: `setup-workspace` `references/human_facing_prose.md`.
Journal values describe this dataset and problem. Do not name the
skills framework, the CLI, or a splitter class in the journal.
Questions use data-science language — not skill ids, `G-*` names, or
the wrapper CLI.

## Procedure

1. Run `python -m skore_skills status`. If `status.setup.pending`
   is non-empty and `status.skills.setup-ml-project` is true,
   load `setup-ml-project` and stop. Do not start this skill.
   When it returns, continue. Do not load it again on this turn.
   If that skill is not installed, name the pending pieces in
   one line and stop. Do not invent `git init`, scaffold, or
   `env init`. If `status.setup.env` or `status.setup.workspace`
   is `declined`, stop in one line. A declined `git` or
   `editable` is not asked again; continue. If `data_analysis` is
   `missing` and `explore-ml-data` is installed, **AskUserQuestion**:
   explore first (default) or continue from facts the user stated.
   Explore loads `explore-ml-data` and stops. Do not invent dataset
   facts. Do not ask this again once `data_analysis` is `present`
   or `skipped`.
2. Run `python -m skore_skills frame show`.
   - **`ask` / `missing_project_locator`**: resolve storage mode
     first, since framing is the first journal write. Present
     **local** (recommended — stored on disk in `reports/`, no
     account needed) vs **hub** (stored on Skore Hub, shared across
     team/agents). MLflow does not support the journal; it stays
     available later for report sync.
     - Persist the choice in `.skore` with:
       ```bash
       python -m skore_skills policy set skore_mode <local|hub>
       python -m skore_skills policy set project.name <project-name>
       python -m skore_skills policy set project.workspace <workspace>
       ```
       For **local**: `<project-name>` defaults to the kebab-case
       package/folder name and `<workspace>` is `reports` (create
       `reports/` if missing; no `reports/README.md`).
       For **hub**: ask the Hub workspace name (MUST NOT contain `/`)
       and host URL (propose `https://skore.probabl.ai`; skip host if
       `SKORE_HUB_URI` is already set) and record
       `policy set project.host <host>`. Ensure an API key exists
       (`SKORE_HUB_API_KEY`, else `skore hub api-key list`, else
       `skore hub api-key generate --host <host> --workspace <workspace>`).
       Do not call `skore.login`.
     - Load `add-python-package` if installed so it runs
       `env add-skore --mode <local|hub> --execute`.
     - Re-run `python -m skore_skills frame show` and continue.
   - If the user stated the project goal ("what done looks like") or
     extra business context, read `python -m skore_skills journal show`
     and record them with:
     ```bash
     python -m skore_skills journal objective --version <V> --text "<goal>"
     python -m skore_skills journal context --version <V> --text "<context>"
     ```
     On a `conflict` (`stale_version`), re-read `journal show`, merge
     if the change is unrelated, otherwise show the user what changed
     and ask how to proceed.
3. When the user is changing a recorded decision and named one
   decision, do not add `--revise` and do not treat `proceed` as the
   end of the turn. Carry `version` from `frame show` and drop that
   decision with:

   ```bash
   python -m skore_skills frame clear --cell <key> --version <V>
   ```

   If `frame clear` returns `conflict` (`stale_version`), show the
   user what changed in the refreshed `gate` and re-run the framing
   gate on the new values before writing again.

   Ask the replacement in this message, the way step 6 asks a
   missing decision. Do not say that `frame show` will ask it.
   When the named decision is the comparison metric and the message
   does not state the new value, say that metric role, prediction
   goal, and folds stay filled, name any existing experiment file
   that still uses the previous metric and is not run, and ask which
   metric replaces it. When the message already states the new value,
   write it with `frame set --version <V> ...` and ask only the
   decisions that are still empty. Do not ask Modify / Keep / Stop.
   Do not load `model-ml-pipeline` or git-close on this turn. When
   they are changing a constraint and did not name a decision,
   **AskUserQuestion** one pick among the filled decisions (skip null
   fields) and stop. JSON `action` is authoritative. Do not invent a
   menu. If the command is missing or exits without JSON, follow
   Fallback below.
4. `stop` — say the JSON `reason` and stop.
5. `ask` / `uncovered` — follow Fallback below, writing via
   `frame set --version <V> prediction_goal=uncovered ...` so
   inapplicable fields are stored as `null`. Say the reuse and change
   lines, and say there is no splitter translation. Do not load
   `build-ml-pipeline`. Stop this turn.
6. `ask` / `missing_keys` or `ask` / `stale_inapplicable` —
   When `stale_inapplicable`, normalize inapplicable fields to `null`
   by calling `frame set --version <V> deployment=<current>` (or
   `prediction_goal=uncovered`) and inspect the returned `gate`.

   When `missing_keys`, read each distinct `reference` in `questions`
   once before asking. Do not open any other file under `references/`.
   Ask every key in `missing` in one message. Horizon, gap, and time
   role are questions only when `missing` lists them, which is after
   deployment is `time`. Generalize-to is a question only when
   `missing` lists it, which is after deployment is `groups`. Do not
   ask any of those in the same message as deployment, and do not add
   a conditional aside. For a question that has `candidates`, those
   are the options. When `candidates` is absent, ask for the value
   the reference describes. Draw on three sources, and only what they
   actually say: the EDA report, free-form text that came with the
   data if any is present (notes, a dictionary, or a README beside
   the raw files), and facts the user stated. Never invent dataset
   facts.

   Write every answered value in one call using the `version` from
   `frame show`:

   ```bash
   python -m skore_skills frame set --version <V> key1="value1" key2="value2"
   ```

   `frame set` automatically writes `null` (`None`) for every field
   made inapplicable by `deployment` or `prediction_goal=uncovered`
   in the same write. Do not pass `"n/a"` for inapplicable fields.
   `"n/a"` is valid only as an explicit answer for `known_at_predict`
   (meaning no column is known at prediction time).

   If `frame set` returns `conflict` (`stale_version`): stop, show
   the user what changed in the returned `gate`, and re-run the
   framing gate on the new values.

   For deployment, the question is the three candidates and nothing
   else. A fold count of `1` is one train/test split drawn from a
   single table. Offer `predefined` only when a separate training
   table and test table already exist; do not write `prefit`.

   Check the `gate` returned by `frame set` (or run `frame show`):
   - If keys are still missing, ask those keys and stop. Do not
     invent their values. Do not ask to confirm the decisions.
   - If `gate.action` is `proceed`, framing is complete: say the
     reuse and change lines below, then follow step 7.

   Reuse and change lines, quoting JSON `decisions` in 2–4 lines:
   these choices are reused for the rest of the experiment so models
   stay comparable, and any one of them can be changed by naming it
   (for example the comparison metric). Do not say "lock" in those
   lines. Do not AskUserQuestion.
7. `proceed` — framing is complete, and the user is not changing a
   named decision. If `translation` is null, say that this framing
   has no splitter translation, do not load `build-ml-pipeline` or
   return to `model-ml-pipeline`, and stop. If `model-ml-pipeline`
   dispatched this turn, return to that coordinator and stop. If no
   experiment script exists and `status.last_experiment` is null, and
   `status.skills.model-ml-pipeline` is true, load that skill and
   stop. Otherwise run
   `python -m skore_skills git end-turn --stage implement`. If JSON
   `action` is `invoke`, load `persist-ml-git` only if
   `status.skills.persist-ml-git` is true and stop. Otherwise load
   `triage-ml-task` only if that skill is installed.

## Live preview

After any turn that updates the project journal (`frame set`,
`frame clear`, `journal objective`, `journal context`), when
`policy.site` is `true` and `export-ml-site` is installed, run
`python -m skore_skills site build --if-stale` before the next
question or stop. In that message, say the website has been updated
and paste the `file://` line from that output verbatim. `policy.site`
`null` or `false` does not enable or build the site. A read-only
`frame show` with no change does not build.

## Stop conditions

- Do not write Python, a pipeline, a test, or experiment notes.
- Do not put a class name or a constructor argument in modelling
  decisions (`TimeSeriesSplit`, `KFold`, `GroupKFold`, `gap=`).
- Do not re-ask a key that is absent from `missing`.
- Do not write `"n/a"` for inapplicable fields; `frame set` stores
  `None` (`null`) for them automatically.
- Do not add an option that is absent from `candidates`.
- Do not open a reference the JSON did not name.
- Always pass `--version <V>` from the latest `frame show` on
  `frame set` and `frame clear`. On `conflict`, re-read, show what
  changed, and re-run the gate — never silently overwrite.
- Do not rewrite `experiments/`, `audit/`, or a report in this skill.
- After a decision is cleared, do not run an existing experiment
  script. Say it still uses the previous splitter/metric and that
  a new experiment will use the updated framing once complete.

## Fallback

Use this when the problem is not classification, regression, or
multi-output regression (or `frame show` returns `uncovered`). Do not
open any other file under `references/`. Do not invent the closed
candidate menu.

Tell the user, in a few lines, that the closed menu does not cover
this case, so the comparison has to be written in words. Ask one
question: what would count as a better result, and what is an honest
baseline. Draw on the EDA report, free-form text shipped with the
data if present, and facts they stated.

Write the decisions with `frame set --version <V>`:
- `prediction_goal=uncovered`
- `metric=<their comparison in words, or empty if not yet stated>`
- `baseline_note=<their baseline in words, or empty if not yet stated>`
- Every other decision is stored as `null` automatically by `frame set`
  (not `"n/a"`).

Do not name a splitter class or write code. Say these choices are
reused for the rest of the experiment so models stay comparable, and
that any one of them can be changed by naming it. There is no
splitter translation.

If they say it is actually classification or regression, write that
`prediction_goal` instead of `uncovered` and stop; the next
`frame show` uses the closed menu.
