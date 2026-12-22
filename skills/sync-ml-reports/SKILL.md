---
name: sync-ml-reports
description: >
  Copy skore reports — and between local and Hub, the project journal —
  between local, Hub, and MLflow, and optionally switch the active
  destination. Trigger when the user asks to sync or migrate reports or the
  journal, switch skore mode, upload reports to Hub or MLflow, or pull
  Hub/MLflow reports onto disk. First mode pick stays in frame-ml-problem.
metadata:
  modelTier: medium
---

# Sync ML Reports

Copy reports (and between local and Hub, the project journal:
objective, context, modelling decisions, and experiments) with the
`skore` CLI. Switch the default destination only when the user asked
to. Do not evaluate, audit, or invent `Project.sync` Python.

## Human-facing prose

Details: `setup-workspace` `references/human_facing_prose.md`.
Ask where reports live (disk, Hub, MLflow) in those words. Do not
name `G-SKORE-MODE`, skill ids, or the wrapper CLI in the
question. `skore sync` output may appear in the close as the
sync table.

## Procedure

1. Run `python -m skore_skills status`. Read `policy.skore_mode`,
   `policy.project`, and `skills`. Local store is the configured
   `project.workspace` (default `reports/`, resolved absolute path).
   Never omit `--from-workspace` / `--to-workspace` on a **local**
   endpoint.

2. If `policy.skore_mode` is unset: STOP. First pick belongs to
   `frame-ml-problem`. Do not ask local / hub / mlflow here. Load
   that skill only if `status.skills.frame-ml-problem` is true and
   the user asked to frame; else one-line skip. The close is only
   this stop: the destination is not chosen yet and is picked at
   problem framing. Do not list local, Hub, or MLflow, a workspace
   name, or a tracking URI. Do not use the source-to-destination
   close below.

3. **AskUserQuestion** for any answer not already in the request.
   Ahead of each question, state in 2–4 lines what the answer
   authorizes — which reports (and journal records, between local and
   Hub) move where, and whether `.skore` (`skore_mode` and
   `project.*`) gets updated — and the facts it rests on: the current
   mode, the discovered report count, the endpoint. A file link is an
   addition, never the context.

   - **Intent.** Switch default destination (`local` ↔ `hub`: sync,
     then update `.skore` `skore_mode` and `project.*`) vs copy only
     (sync, leave `.skore` unchanged). Switching to `mlflow` is
     copy-only for reports because MLflow does not store the project
     journal.
   - **Destination** — `local` (disk, no account), `hub`
     (https://skore.probabl.ai), `mlflow` (reports only; tracking
     server). Hub: ask the workspace name (it MUST NOT contain `/`)
     and the host URL. Propose `https://skore.probabl.ai`. Confirm a
     bare host as `https://<host>`. If `SKORE_HUB_URI` is already
     set, use that host and do not re-ask. MLflow: ask
     `tracking_uri`; confirm a bare `host:port` as
     `http://host:port`. Do not default the URI.
   - **Project name** if `policy.project.name` is missing.
   - **Dry-run first** vs transfer now.

   If intent is **switch** and destination equals
   `policy.skore_mode`, stop in one line.

4. Destination extras: load `add-python-package` only if
   `status.skills.add-python-package` is true, for Skore at the
   **destination** mode (`env add-skore --mode <dest>`). If that
   skill is missing, name Skore for the destination and stop. Do
   not splice `pip install` / `skore[...]` here.

5. If Hub is source or destination, a key must exist before
   `skore sync`. `SKORE_HUB_API_KEY`, when set, is enough and
   wins over the registry; do not generate. Otherwise run
   `skore hub api-key list`. A row for this host and workspace
   is enough. If that row is missing, run:

   ```bash
   skore hub api-key generate --host <host> --workspace <workspace>
   ```

   `generate` opens a browser device login and stores the key.
   Wait for it. Do not pass `--force` unless the user asked to
   replace a key. Do not call `skore.login`. Do not read
   `~/.skore.hub/credentials.json` or `.skore` for the secret.

6. Build `skore sync` (between `local` and `hub`, `skore sync` copies
   both reports and the project journal). If `skore` is not on PATH,
   name the `skore` console script from the skore package and stop.
   Do not call `skore.Project.sync` in Python.

   ```bash
   skore sync <project> --from=<source_mode> --to=<dest_mode>
   ```

   Source mode is `policy.skore_mode`. Add:

   | Endpoint | Flags |
   |---|---|
   | local | `--from-workspace` or `--to-workspace` = resolved `reports/` |
   | hub | `--from-workspace` or `--to-workspace` = Hub workspace name (required) |
   | mlflow | `--tracking-uri=...`; never `*-workspace` |

   `--to-project` only if the destination name differs.
   `--host <host>` when a Hub endpoint is involved, unless
   `SKORE_HUB_URI` is already that host. There is no built-in
   default host. `--both` only if the user asked to copy
   missing reports both ways. Otherwise one-way.

   If the user picked dry-run first, run with `--dry-run`, show
   the plan, then ask to transfer. Live run omits `--dry-run`.

   Usage/auth/backend errors: name stdout/stderr and stop. Do not
   invent a Python fallback. Empty output `No reports to
   synchronize.` is success (nothing to copy; a **switch** may
   still continue).

7. **Switch intent only** (`local` ↔ `hub`), after a successful (or
   empty) sync: update the project locator in `.skore`:

   ```bash
   python -m skore_skills policy set skore_mode <dest>
   python -m skore_skills policy set project.name <project-name>
   python -m skore_skills policy set project.workspace <workspace>
   ```

   Set `policy set project.host <host>` when switching to `hub`
   (or `policy set project.host none` when switching to `local`).
   Because `experiments/<name>.py`, `audit/<name>.py`, and CLI
   commands all open the project via `open_project(PROJECT_ROOT)`,
   updating `.skore` switches every script without rewriting files.
   If dest is **local**, `mkdir reports` (`exist_ok`); no README.
   If **hub**, do not create `reports/`.

   **Copy-only:** do not `policy set` or mkdir.

## Stop conditions

- Do not steal first mode pick when `skore_mode` is unset.
- Do not switch the active journal destination to `mlflow` (copy
  reports only; MLflow does not store the project journal).
- Do not silently change a recorded mode; switch requires the
  switch intent (or an explicit user request to switch).
- Do not `git commit`.
- Do not evaluate, `experiment.run`, `project.put`, or audit.
- Do not pass `*-workspace` on an MLflow endpoint.
- Do not omit `*-workspace` on a local or Hub endpoint.

## End of turn

### User-facing close

This close applies only after a sync. An unset `policy.skore_mode`
uses the step-2 stop instead.

Short story: source → destination (noting that the project journal
synced too between local and Hub), whether policy changed, and the
`skore sync` table or `No reports to synchronize.` Do not dump
experiment files.

Then `python -m skore_skills git end-turn --stage evaluate`
(the persist bucket for this work; this is not a CV run). If
JSON `action` is `invoke`, load `persist-ml-git` only if
`status.skills.persist-ml-git` is true and stop; that skill
returns to triage. If persist is missing, name the pending
`staged` paths and stop. Otherwise load `triage-ml-task` only if
`status.skills.triage-ml-task` is true; else stop. No `git
commit`.
