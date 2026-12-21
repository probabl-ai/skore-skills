---
name: sync-ml-reports
description: >
  Copy skore reports and the project journal (objective, context, modelling
  decisions, and experiments) between local and Hub, or sync reports with
  MLflow, and optionally switch the active project destination in `.skore`.
  Trigger when the user asks to sync or migrate reports or the journal, switch
  skore mode, upload reports to Hub or MLflow, or pull Hub/MLflow reports onto
  disk. First mode pick belongs to frame-ml-problem.
metadata:
  modelTier: medium
---

# Sync ML Reports

Copy reports — and between local and Hub, the full project journal
(objective, context, modelling decisions, and experiment records) —
with the `skore` CLI. Switch the active destination only when the user
asked to. Do not evaluate, audit, or invent `Project.sync` Python.

## Human-facing prose

Details: `setup-workspace` `references/human_facing_prose.md`.
Ask where reports and the journal live (disk, Hub, MLflow) in those
words. Do not name `G-SKORE-MODE`, skill ids, or the wrapper CLI in
the question. `skore sync` output may appear in the close as the sync
table.

## Procedure

1. Run `python -m skore_skills status`. Read `policy.skore_mode`,
   `policy.project`, and `skills`. Local store is the configured
   `project.workspace` (default `reports/`, resolved absolute path).
   Never omit `--from-workspace` / `--to-workspace` on a **local**
   endpoint.

2. If `policy.skore_mode` is unset: STOP. First pick belongs to
   `frame-ml-problem`. Do not ask local / hub / mlflow here. The close
   is only this stop: the storage destination is not chosen yet and is
   picked at problem framing.

3. **AskUserQuestion** for any answer not already in the request.
   Ahead of each question, state in 2–4 lines what the answer
   authorizes — which reports (and journal records, between local and
   Hub) move where, and whether `.skore` gets updated — and the facts
   it rests on.

   - **Intent.** Switch default destination (sync, then update
     `.skore` `skore_mode` and `project.*` locator) vs copy only
     (sync, leave `.skore` unchanged). Note: switching to `mlflow`
     is copy-only for reports because MLflow does not store the
     project journal.
   - **Destination**: `local` (disk, no account), `hub`
     (https://skore.probabl.ai), or `mlflow` (reports only; tracking
     server). Hub: ask workspace name (MUST NOT contain `/`) and host
     URL (propose `https://skore.probabl.ai`; skip host if
     `SKORE_HUB_URI` is set). MLflow: ask `tracking_uri`; confirm bare
     `host:port` as `http://host:port`.
   - **Project name** if `policy.project.name` is missing.
   - **Dry-run first** vs transfer now.

   If intent is **switch** and destination equals `policy.skore_mode`,
   stop in one line.

4. Destination extras: load `add-python-package` only if
   `status.skills.add-python-package` is true, for Skore at the
   **destination** mode (`env add-skore --mode <dest>`). If that skill
   is missing, name Skore for the destination and stop.

5. If Hub is source or destination, ensure an API key exists before
   `skore sync`. `SKORE_HUB_API_KEY`, when set, wins. Otherwise run
   `skore hub api-key list`. If missing for this host and workspace,
   run:

   ```bash
   skore hub api-key generate --host <host> --workspace <workspace>
   ```

   Wait for browser device login. Do not call `skore.login`. Do not
   read `~/.skore.hub/credentials.json` or `.skore` for secrets.

6. Run `skore sync` (note: between `local` and `hub`, `skore sync`
   synchronizes both reports and the project journal — objective,
   context, modelling decisions, and experiment rows):

   ```bash
   skore sync <project> --from=<source_mode> --to=<dest_mode>
   ```

   | Endpoint | Flags |
   |---|---|
   | local | `--from-workspace` or `--to-workspace` = resolved `reports/` |
   | hub | `--from-workspace` or `--to-workspace` = Hub workspace name (required) |
   | mlflow | `--tracking-uri=...`; never `*-workspace` |

   Add `--to-project` only if destination name differs, `--host <host>`
   when Hub is involved and `SKORE_HUB_URI` is unset, `--both` for
   two-way sync, and `--dry-run` first when requested.

7. **Switch intent only** (`local` ↔ `hub`), after a successful (or
   empty) sync: update `.skore`:
   ```bash
   python -m skore_skills policy set skore_mode <dest>
   python -m skore_skills policy set project.name <project-name>
   python -m skore_skills policy set project.workspace <workspace>
   ```
   (Plus `policy set project.host <host>` when switching to `hub`, or
   `policy set project.host none` when switching to `local`.)
   Because `experiments/<name>.py`, `audit/<name>.py`, and CLI helpers
   all call `open_project(PROJECT_ROOT)`, switching `.skore` updates
   every script automatically — no need to rewrite experiment files.
   If dest is **local**, create `reports/` (`exist_ok`); no README.

   **Copy-only:** do not `policy set` or create `reports/`.

## Stop conditions

- Do not steal the first mode pick when `skore_mode` is unset.
- Do not switch the active journal destination to `mlflow` (MLflow
  does not support the journal; copy reports only).
- Do not silently change a recorded mode.
- Do not `git commit`, evaluate, `experiment.run`, or audit.
- Do not pass `*-workspace` on an MLflow endpoint.
- Do not omit `*-workspace` on a local or Hub endpoint.

## End of turn

Short story: source → destination (noting that journal records synced
too when moving between local and Hub), whether `.skore` policy
changed, and the `skore sync` table or `No reports to synchronize.`

Then `python -m skore_skills git end-turn --stage evaluate`. Load
`persist-ml-git` if `invoke`, else `triage-ml-task` if installed.
No `git commit`.
