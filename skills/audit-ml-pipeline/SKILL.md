---
name: audit-ml-pipeline
description: >
  Audit a persisted skore report read-only against reports, produce a reusable
  digest, create one `aside` idea per fired issue or tip check in the project
  journal, and propose post-audit idea upkeep (discard, promote, or run a
  backlog item). Never call `skore.evaluate`, `experiment.run`, or
  `project.put`.

  TRIGGER when a completed run needs an audit, the user asks to audit, show,
  or re-audit an experiment, or wants checks and metrics from a stored report.

  STOP when `status.setup.pending` is non-empty (load `setup-ml-project`), or
  when there is no approved experiment, no report, or no agent feature.

  HOW TO USE: confirm experiment notes, script, smoke, and report; place
  `audit/<name>.py` from `templates/audit.py`; copy `templates/materialize.py`
  to scratch; execute once; derive G-AUDIT-FINDING; create check ideas with
  `experiment create --source-id <id> --check-code <code>`; then run the
  continue-or-close gate and propose upkeep. Resolve skore symbols with
  `api get`.
metadata:
  role: helper
  modelTier: medium
---

# Audit ML Pipeline

Per-experiment, human-readable narrative of a skore report. The `# %%`
file (`audit/<name>.py`) is the human notebook and is not executed.
`materialize.py` writes the digest and HTML viewers in one run,
read-only against stored reports. After the digest is written, this
skill creates one `aside` idea per fired issue or tip check in the
project journal and proposes upkeep.

## Human-facing prose

Details: `setup-workspace` `references/human_facing_prose.md`.
Audit markdown and `#` comments describe **this** report's findings —
not the skills framework, the CLI, or the command that produced an
output. Questions, replies, and the close narrative use data-science
language — not skill ids, `G-*` names, or the wrapper CLI. Trailing
locator tokens stay index strings. `<!-- results-embed: … -->` is a
site marker.

## Where things live

| Path | Durability | Who writes it | What it holds |
|---|---|---|---|
| `audit/<name>.py` | **Durable** (in git) | This skill, once per experiment | Bare-expression cells using `open_project(PROJECT_ROOT)`. Not executed by the agent |
| `scratch/audit/<name>/audit.md` | Ephemeral (gitignored) | `materialize.py` | `repr` of checks display and metrics frame. `audit finding` parses this |
| `scratch/audit/<name>/materialize.py` | Ephemeral (gitignored) | This skill, from `templates/materialize.py` | Re-opens the report via `open_project(PROJECT_ROOT)`. Writes checks, metrics, `audit.md`, extra viewers, `accessors.txt` |
| `scratch/audit/<name>/accessors.txt` | Ephemeral (gitignored) | `materialize.py` | `help()` trees for Additional report view labels |
| `scratch/results/<name>/checks.html`, `metrics.html`, extra `<slug>.html`/`.png` | Ephemeral (gitignored) | `materialize.py` | Per-item viewers the site embeds under `## Results` |

## Read-only contract (against reports)

**Allowed in `audit/<name>.py` and `materialize.py`:**
- `open_project(PROJECT_ROOT)` — open the configured project.
- `project.summarize()` and `project.get(REPORT_ID)`.
- Every `report.*` accessor (`report.checks.summarize()`, `report.metrics.summarize()`, Displays).
- Read-only imports from `<pkg>`.

**Forbidden:**
- `skore.evaluate(...)`, `experiment.run(...)`, or `project.put(...)`.
- Snapshot writes (`write_text` of HTML, `locator.txt`) or `help()` loops inside durable `audit/<name>.py` (those stay in `scratch/audit/<name>/materialize.py`).
- Writes to `data/`, `reports/`, or `src/<pkg>/`.
- `warnings.filterwarnings(...)` unless explicitly requested.

## Stop conditions

- **Setup still pending.** Run `python -m skore_skills status` first.
  If `status.setup.pending` is non-empty and
  `status.skills.setup-ml-project` is true, load `setup-ml-project`
  and stop.
- **No report → STOP.** Four-way pairing is required:
  `python -m skore_skills design consent --name <name>` (`proceed`),
  `experiments/<name>.py`, passing smoke test
  `tests/smoke/test_<name>.py`, and a stored report for `<name>`.
  Never call `skore.evaluate`, `experiment.run`, or `project.put` to
  recover a missing report.
- **`project.get(...)` is by id, not key.** Local: `report.id` (also
  `experiment.id` from `experiment show --name <name>` or `summary["id"]`).
  Hub: read the backend report id from `project.summarize().frame()`
  (or `skore:report:<type-singular>:<N>` from the put URL). Never pass
  `<name>` to `project.get(...)`.
- **Symbol from memory is forbidden.** Confirm skore symbols with
  `python -m skore_skills api get`.
- **Agent feature missing → STOP and delegate** to
  `add-python-package`. Never run `pixi add` / `uv add` here.
- **One audit file per experiment name:** `audit/<name>.py` (no `NN_`
  prefix).
- **The post-audit gate is mandatory** unless the user already closed
  the audit: Additional report view / Custom query / Custom plot /
  Close audit.

## Pre-flight — emit before any audit write or execution

```
Pre-flight (audit-ml-pipeline):
- [ ] Experiment name confirmed: <name>
      Evidence: experiment show --name <name> & design consent proceed
- [ ] Four-way pairing complete:
        project experiment <name> (notes approved/history)
        experiments/<name>.py
        tests/smoke/test_<name>.py (passing)
        audit/<name>.py
- [ ] Report present in skore Project under key=<name>
- [ ] Agent feature available (ipython)
- [ ] API CLI consulted for skore symbols used
- [ ] Template copied with open_project(PROJECT_ROOT), NAME=<name>, REPORT_ID=<id>
- [ ] Read-only contract against reports acknowledged (no evaluate / run / put)
- [ ] G-AUDIT-FINDING derived via `audit finding --name <name>`
- [ ] Check ideas recorded via `experiment create --source-id <id> --check-code <code>`
- [ ] Post-audit gate answered: additional view | query | plot | close
```

## Before execution

Emit 1–3 natural sentences immediately before writing or running
`materialize.py`: this is local read-only report materialization, not
retraining — it opens the persisted report, computes checks and
metrics, and writes the digest and HTML viewers under `scratch/`. Do
not invent minutes.

## Audit file contract

Filename: `audit/<name>.py`. Template: `templates/audit.py`.
Substitutions:
- `<pkg>` → package name from `src/<pkg>/`
- `<name>` → experiment name (no `NN_` prefix)
- `<id>` → report id for `project.get(REPORT_ID)`
- `<REPORT_LOCATOR>` → normalized locator from `loop locator --name <name>`

Both `audit/<name>.py` and `scratch/audit/<name>/materialize.py` open
the project via `open_project(PROJECT_ROOT)` from
`skore_skills.project`. Keep bare expressions (no `print(repr(...))`).
Details: `references/cell_anatomy.md`.

## Execution contract

1. Run `python -m skore_skills review consent --name <name>`.
   - `stop` → name missing `report.html` and stop.
   - `audit` → write `audit/<name>.py`, run `style`, copy
     `templates/materialize.py` to `scratch/audit/<name>/materialize.py`,
     and run it once with the composed-dev Python from `env verify`.
   - `proceed` → digest exists; do not re-run unless user asked to
     re-audit.
2. When `policy.notebooks` is `true`, run
   `python -m skore_skills notebook fill audit/<name>.py` (adding
   `--html` only when `policy.site` is `true`).
3. Derive G-AUDIT-FINDING:
   ```bash
   python -m skore_skills audit finding --name <name>
   ```
   Paste JSON `finding` verbatim.

## Creating check ideas & proposing upkeep

For every issue and tip code returned by `audit finding --name <name>`
(`issues` then `tips`), read the check's documentation URL from
`audit.md` and create one `aside` idea in the project journal using
the experiment's canonical id (`experiment.id` from
`python -m skore_skills experiment show --name <name>`):

```bash
python -m skore_skills experiment create \
  --name <short-slug> \
  --question "<one-line question addressing the check>" \
  --status aside \
  --source-id <experiment-id> \
  --check-code <CODE> \
  --notes-file scratch/audit/<name>/<CODE>.md
```

- Put the check's recommendation (from its documentation URL) in the
  notes file.
- If `experiment create` exits with `conflict`:
  - Duplicate `(source_id, check_code)` → that check idea was already
    raised; skip it cleanly.
  - Duplicate `name` → pick another readable slug and retry.
- After check ideas are created (and after the Continue auditing gate
  closes on a direct audit, or when handing back), check
  `python -m skore_skills experiment list` and **propose upkeep**:
  discard ideas that are not relevant, promote promising ideas to the
  backlog, or run something already waiting in the backlog.

## Continue auditing

After the initial digest and every refresh, unless the user already
closed the audit, **AskUserQuestion** with one pick in this exact
order (none recommended):
1. **Additional report view** — menu labels are **exactly** the names
   under `Displays` in `scratch/audit/<name>/accessors.txt`. Confirm
   the picked name with `api get`. Append below `## Core audit
   complete` in `audit/<name>.py` and append to `EXTRA` in
   `materialize.py`.
2. **Custom query** — wait for one concrete read-only question and
   append minimal accessor cells.
3. **Custom plot** — only when `accessors.txt` has no matching
   Display; load `plot-ml-figure` if installed.
4. **Close audit** — continue to § End of turn.

After any edit: run `style`, re-run `materialize.py`, `notebook fill`
when notebooks are on, re-run `audit finding --name <name>`, run
`site build --if-stale` when site policy is true, and re-present this
gate.

## End of turn

**Dispatched** (`review-ml-experiment`, `evaluate-ml-pipeline`, or
`model-ml-pipeline`), after **Close audit**: run
`python -m skore_skills audit finding --name <name>` and
`python -m skore_skills loop locator --name <name>`. Return the
digest, JSON `finding`, JSON `locator`, created check-idea names, and
optional headline to the caller. Stop.

**Direct free-text audit, after Close audit:**
1. Run `python -m skore_skills loop artifacts --name <name>`.
2. Run `python -m skore_skills loop notebooks --name <name>`. On
   `convert`, run `notebook fill` (`--html` when `html` is true) for
   listed sources and re-run until `skip`.
3. Load `manage-ml-backlog` in **record-outcome mode** (if installed)
   with the digest, G-AUDIT-FINDING, and locator so `experiment.notes`
   is updated with audit findings and `## Results`.
4. When `policy.site` is true and `export-ml-site` is installed, run
   `python -m skore_skills site build --if-stale` and paste the
   `file://` line verbatim.
5. User-facing close: 2–6 sentences from Checks + Metrics, propose
   idea upkeep (discard / promote / run a backlog row) when check
   ideas were created, then trailing JSON `locator` and
   G-AUDIT-FINDING.
6. Run `python -m skore_skills git end-turn --stage evaluate`. Load
   `persist-ml-git` if `invoke`, else `triage-ml-task` if installed.
   Never run `git commit` here.

## Failure modes and recovery

Detailed recovery steps in `references/failure_modes.md`.
