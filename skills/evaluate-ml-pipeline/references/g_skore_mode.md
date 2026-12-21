# Project mode and locator in `.skore`

Owned by **`frame-ml-problem`**. Ask and persist `policy.skore_mode`
and the project locator (`project.name`, `project.workspace`, and
optional `project.host`) at the beginning of framing (or before the
first journal write from another skill such as `shape-user-idea`),
not at first evaluation.

## Supported journal modes: `local` and `hub`

Only `local` and `hub` projects store the skore project journal
(objective, context, modelling decisions, experiments, notes).
MLflow projects do not store a journal (`NotImplementedError`); MLflow
remains available as a report destination via `sync-ml-reports`.

### Local mode (default)

Stored in `.skore`:
- `skore_mode`: `"local"`
- `project.name`: `"<project-name>"` (kebab-case package/folder name)
- `project.workspace`: `"reports"` (relative to project root; create
  `reports/` without a README)

### Hub mode

Stored in `.skore`:
- `skore_mode`: `"hub"`
- `project.name`: `"<project-name>"`
- `project.workspace`: `"<hub-workspace>"` (single identifier; MUST NOT contain `/`)
- `project.host`: `"<hub-host>"` (e.g. `https://skore.probabl.ai`; omit if `SKORE_HUB_URI` is already set)

**API key**, before opening any Hub project: do not call `skore.login`.
`SKORE_HUB_API_KEY`, when set, wins and is enough. Otherwise run
`skore hub api-key list`. If no row exists for this host and
workspace, run:

```bash
skore hub api-key generate --host <host> --workspace <workspace>
```

and wait for the browser device login. Do not pass `--force` unless
the user asked to replace the key. Do not read
`~/.skore.hub/credentials.json` or `.skore` for secrets.

## Opening the project

CLI commands, `materialize.py` scripts, `experiments/<name>.py`, and
`audit/<name>.py` all open the project via:

```python
from skore_skills.project import open_project

project = open_project(PROJECT_ROOT)
```

`open_project(PROJECT_ROOT)` reads the locator from `.skore` and
returns the configured `skore.Project`. Switching between `local` and
`hub` in `sync-ml-reports` updates `.skore` without needing to rewrite
every experiment or audit script.

## Skore install extra

After recording `skore_mode`, load `add-python-package` if installed
so it runs `env add-skore --mode <local|hub> --execute`.

## MLflow reports (via `sync-ml-reports`)

When syncing reports to/from MLflow, `skore sync` uses
`--tracking-uri=<mlflow-tracking-uri>` (never `*-workspace`), and
`env add-skore --mode mlflow --execute` installs `skore[mlflow]`.
