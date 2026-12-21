# G-SKORE-MODE in detail

Owned by **`frame-ml-problem`**. Ask and persist `policy.skore_mode`
and the project locator (`project.name`, `project.workspace`, optional
`project.host`) at the beginning of framing (or before the first
journal write from another skill such as `shape-user-idea`), not at
first evaluation or workspace setup.

Only **`local`** and **`hub`** projects store the skore project
journal (`objective`, `context`, `modelling_decisions`, experiments,
notes). **`mlflow`** projects do not store a journal
(`NotImplementedError`); MLflow remains available as a report
destination via `sync-ml-reports`.

Full deep dive on the Skore Project mode gate and `.skore` locator.
Cross-referenced from `frame-ml-problem` (gate owner),
`evaluate-ml-pipeline`, `add-python-package` (skore extra), and
`audit-ml-pipeline` § Read-only contract.

## Opening the project

CLI commands, `materialize.py`, `experiments/<name>.py`, and
`audit/<name>.py` all open the configured project via:

```python
from skore_skills.project import open_project

project = open_project(PROJECT_ROOT)
```

`open_project(PROJECT_ROOT)` reads `skore_mode` and `project.*` from
`.skore` and constructs the `skore.Project` below. Switching between
`local` and `hub` in `sync-ml-reports` updates `.skore` without
rewriting experiment or audit files.

## Project init forms — concrete side-by-side

The three forms are not "swap one word" variants; the argument shape
changes per mode.

### Local mode (default)

```python
import skore

from <pkg> import PROJECT_ROOT

project = skore.Project(
    name="<project-name>",
    mode="local",
    workspace=str(PROJECT_ROOT / "reports"),
)
```

### Hub mode

```python
import skore

# Auth is an API key, not skore.login. Mint it once with
# `skore hub api-key generate --host <host> --workspace <workspace>`.
project = skore.Project(
    name="<project-name>",
    mode="hub",
    workspace="<hub-workspace>",
    host="<hub-host>",
)
```

### MLflow mode

```python
import skore

# No login() — auth (if any) is the MLflow server's concern.
project = skore.Project(
    name="<experiment-name>",
    mode="mlflow",
    tracking_uri="<mlflow-tracking-uri>",
)
```

`name=` is the **MLflow experiment name**; reports persist as MLflow
model artifacts in runs created under that experiment. `tracking_uri=`
is an **mlflow-only** kwarg — the URI of the MLflow tracking server
(e.g. `http://127.0.0.1:5000`, `https://mlflow.acme.internal`, or a
`file:./mlruns` / `sqlite:///mlflow.db` local backend). The
`project.put("<key>", report)` `key` becomes the **run name**.
Source: https://docs.skore.probabl.ai/stable/reference/api/skore.Project.html

### Diff at a glance

| Concern | Local | Hub | MLflow |
|---|---|---|---|
| `skore.login` | not used | **gone** — do not call it | not used |
| API key | not used | `SKORE_HUB_API_KEY`, else the key from `skore hub api-key generate --host <host> --workspace <workspace>` | not used |
| `name=` argument | `name="<project-name>"` (bare) | `name="<project-name>"` (bare — the Hub project name) | `name="<experiment-name>"` (MLflow experiment name) |
| `mode=` argument | `mode="local"` | `mode="hub"` | `mode="mlflow"` |
| `workspace=` argument | **required**: `workspace=str(PROJECT_ROOT / "reports")` (on-disk dir) | **required**: `workspace="<hub-workspace>"` (the Hub workspace name) | **MUST be absent** — `tracking_uri=` is used instead |
| `host=` argument | not used | **required** unless `SKORE_HUB_URI` is already that host: `host="<hub-host>"` | not used |
| `tracking_uri=` argument | not used | not used | **required**: the MLflow tracking server URI |
| Install command | `env add-skore --mode local --execute` | `env add-skore --mode hub --execute` | `env add-skore --mode mlflow --execute` (`mlflow>=3` required) |
| Pre-condition | `reports/` exists (create at this gate; no README) | Skore Hub account, workspace access, and an API key for that host and workspace | reachable MLflow tracking server at `<uri>` |

## The gate — AskUserQuestion shape

Fires at the beginning of framing (before the first journal write).
Never silent, and **always presents the journal modes** (`local` /
`hub`) as selectable choices — even if the user has used skore in
`local` mode in prior projects, **and even if the current folder
already contains skore-hub configuration** (`SKORE_HUB_URI`,
`SKORE_HUB_API_KEY`, or a row from `skore hub api-key list`).
Detected hub config is *detection, not a decision*: it MAY set the
highlighted default, but it MUST NOT skip asking. (MLflow does not
support the journal and stays available via `sync-ml-reports`.)

### Structured pick with default and follow-up

1. **Mode.** Options:
   - `local` — artifacts on disk, no account needed, recommended
     for solo work.
   - `hub` — artifacts on https://skore.probabl.ai, requires
     account + workspace access, recommended for team
     collaboration.
   - `mlflow` — artifacts pushed to an MLflow tracking server (the
     skore `skore[mlflow]` backend integration), recommended when
     the team already runs MLflow or standardizes on it for
     experiment storage.

   Default proposal: `local`.

2. **Hub workspace name and host** (only when mode is `hub`).
   The workspace is a free-form org/team identifier. The agent
   cannot infer it; the user must know it. If the user picks
   `hub` without a workspace name, surface that they need to
   create or join one at https://skore.probabl.ai first.

   **Validation**: the workspace name MUST NOT contain `/`. The
   `workspace=` value is a single Hub workspace identifier passed as
   its own kwarg (e.g. `workspace="acme-corp"`), not a path and not a
   `<workspace>/<project>` join — a `/` is not a valid Hub workspace
   name. If the user types `acme/datasci`, ask whether `acme` was the
   intended workspace and `datasci` is part of the project name. Do
   not silently accept slashes — that produces an invalid workspace
   identifier at runtime.

   The host is the Hub address passed as `host=` (for example
   `https://skore.probabl.ai`). Propose that URL. Confirm a bare
   host as `https://<host>`. If `SKORE_HUB_URI` is already set,
   use it and do not re-ask. There is no built-in default: omitting
   `host=` with `SKORE_HUB_URI` unset raises `ValueError`.

   **API key**, before any Hub `Project(...)`. Do not call
   `skore.login`. `SKORE_HUB_API_KEY`, when set, wins and is
   enough; it is bound to one workspace. Otherwise run
   `skore hub api-key list`. A row for this host and workspace
   is enough. If that row is missing, run
   `skore hub api-key generate --host <host> --workspace <workspace>`
   and wait for the browser device login. Do not pass `--force`
   unless the user asked to replace a key. Do not read
   `~/.skore.hub/credentials.json` or `.skore` for the secret.

3. **MLflow tracking URI** (only when mode is `mlflow`). Free-form
   string — the `tracking_uri=` passed to `skore.Project(...)`.
   The agent **cannot** infer the server address; the user must
   supply it. Accept the forms MLflow itself accepts:
   - an HTTP(S) tracking server — `http://127.0.0.1:5000`,
     `https://mlflow.acme.internal`;
   - a database backend — `sqlite:///mlflow.db`,
     `postgresql://…`;
   - a local file store — `file:./mlruns` or an absolute `file:`
     path.

   If the user picks `mlflow` without knowing the URI, surface that
   they need a running tracking server (or a local backend path)
   before reports can be pushed — do NOT default the URI silently.
   A bare host:port without a scheme (e.g. `localhost:5000`) should
   be confirmed as `http://localhost:5000` rather than passed
   verbatim.

### Free-text resolution

- Explicit naming of `local` / `hub` / `mlflow` resolves
  immediately.
- "use the cloud one" / "store remotely" → `hub`.
- "store locally" / "no account" → `local`.
- "push to mlflow" / "our mlflow server" / "track in mlflow" →
  `mlflow` (then ask for the tracking URI).
- Urgency phrasing ("quick" / "you pick") does NOT resolve — falls
  through to the structured ask.

## What the gate determines

The recorded `skore mode:` decision drives three downstream
artifacts:

| Downstream artifact | local-mode shape | hub-mode shape | mlflow-mode shape |
|---|---|---|---|
| `<SKORE_PROJECT_INIT>` in `experiments/NN_*.py` and `audit/NN_*.py` | `skore.Project(name="<project-name>", mode="local", workspace=str(PROJECT_ROOT / "reports"))` | `skore.Project(name="<project-name>", mode="hub", workspace="<hub-workspace>", host="<hub-host>")` | `skore.Project(name="<experiment-name>", mode="mlflow", tracking_uri="<mlflow-tracking-uri>")` |
| Skore install (via `add-python-package`) | `env add-skore --mode local --execute` | `env add-skore --mode hub --execute` | `env add-skore --mode mlflow --execute` (the `mlflow>=3` pin is encoded) |
| `policy.skore_mode` (`.skore`) | `local` | `hub` | `mlflow` |

`name=` is a bare project name in **all three** modes — local uses it
directly, hub uses it as the Hub project name, mlflow uses it as the
MLflow experiment name. What changes is the **companion kwarg**:
`workspace=` is required by local (an on-disk directory `Path`) and by
hub (the Hub workspace identifier `str`). Hub also takes `host=`
unless `SKORE_HUB_URI` is already that host. MLflow takes
`tracking_uri=` instead and rejects `workspace=`. These are not "swap
one word" differences; the substitution marker exists precisely
because the companion kwargs change.

## Persistence

Record the mode and project locator in `.skore`:

```bash
python -m skore_skills policy set skore_mode <local | hub>
python -m skore_skills policy set project.name <project-name>
python -m skore_skills policy set project.workspace <workspace>
```

If **local**, `<workspace>` defaults to `reports`; create `reports/`
if missing (`mkdir`, exist_ok) and do not write a README. If **hub**,
also record `policy set project.host <host>` (unless `SKORE_HUB_URI`
is already set) and do not create `reports/`. On later sessions, read
`status.policy.skore_mode` and `status.policy.project` and skip
re-asking.

## Post-run report locator

`experiment.run(...)` stores the report under `experiment.name` with
`report.id == experiment.id` and prints the Hub URL in Hub mode.
After it succeeds, preserve stdout and use the newest matching-key
row from `project.summarize().frame()` (`index.get_level_values("id")`)
as the source of the backend report id (`id.txt`). Store one
normalized Markdown locator in `locator.txt`:

| Mode | Locator |
|---|---|
| local | `local workspace: [reports/](../reports/) · id: <id>`; the user-facing message also gives the resolved absolute `reports/` path |
| hub | Exact `Consult your report at …` URL printed by `put`, plus the id. If older Skore prints no report URL, link the Hub project landing page and label it as a project link |
| mlflow (sync only) | Exact emitted `View run …` URL when available; otherwise the standard run URL only for HTTP(S) tracking. Non-HTTP or nonstandard tracking records URI + experiment id + run id as text |

Do not synthesize Hub report URLs: the frontend URL is backend
owned. Do not link local serialized report files: their layout is
private. Do not turn `file:`, `sqlite:`, or `databricks` tracking
URIs into guessed browser URLs. A missing locator is
`n/a — backend did not expose a locator`, never an invented URL.

## Switching mid-project

Do not silently change a recorded mode. If the user asks to
switch destination or migrate existing reports/journal, load
**`sync-ml-reports`** when that skill is installed (it runs
`skore sync`, then — on switch intent between `local` and `hub` —
updates `.skore` `skore_mode` and `project.*` and installs extras).
If that skill is missing, one-line skip; do not invent `skore sync`
or `Project.sync` from this reference.

## Out of scope

- **Running / provisioning the MLflow server.** When the user picks
  `mlflow`, the gate captures the `tracking_uri=` but does NOT
  stand up the tracking server, create the backing database, or
  configure object storage. A reachable server (or a local
  `file:`/`sqlite:` backend) at the supplied URI is the user's
  responsibility — surface that pre-condition rather than spinning
  one up.

- **Provisioning the MLflow backing store for `delete`.**
  `skore.Project.delete(name=..., mode="mlflow", tracking_uri=...)`
  is supported (it removes the matching MLflow experiment), but it
  raises `LookupError` if no experiment exists at the given
  `tracking_uri`. This skill does not stand up or seed that server;
  a reachable tracking store is the user's responsibility.

- **Skore Hub account creation.** The gate assumes the user has an
  account when they pick `hub`. Sign-up is a probabl.ai concern
  (https://probabl.ai/skore); this skill won't drive the user
  through it.
