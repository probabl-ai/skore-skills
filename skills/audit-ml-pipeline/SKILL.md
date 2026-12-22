---
name: audit-ml-pipeline
description: >
  Audit a persisted skore report read-only, produce a reusable
  digest, create one `aside` idea per fired issue or tip check in the project
  journal, and propose post-audit idea upkeep. Do not execute
  `audit/<name>.py`. Run `materialize.py` once. Never call `skore.evaluate`,
  `experiment.run`, or `project.put`.

  TRIGGER when a completed run needs an audit, or the user asks to audit,
  show, or re-audit an experiment.

  STOP when `status.setup.pending` is non-empty (load `setup-ml-project`), or
  when there is no approved design, no report, or no agent feature.

  HOW TO USE: confirm experiment notes, script, smoke, and report; place
  `audit/<name>.py` and `materialize.py`; execute once; derive
  G-AUDIT-FINDING; create check ideas; then run the continue-or-close gate
  and propose upkeep. Resolve skore symbols with `api get`.
metadata:
  role: helper
  modelTier: medium
---

# Audit ML Pipeline

Per-experiment, human-readable narrative of a skore report. The
`# %%` file is the human notebook and is not executed. `materialize.py`
writes the digest and the HTML viewers in one run. Read-only against
stored reports; after the digest is written, this skill creates one
`aside` idea per fired issue or tip check in the project journal and
proposes upkeep.

## Human-facing prose

Details: `setup-workspace` `references/human_facing_prose.md`.
Audit markdown and `#` comments describe **this** report's findings
— not the skills framework, the CLI, or the command that produced
an output. Questions, replies, and the close narrative use the
same data-science language — not skill ids, `G-*` names, or the
wrapper CLI. Trailing locator tokens stay index strings. Do not
put API tutorials, version floors, or locator recipes in
`audit/<name>.py`. `<!-- results-embed: … -->` is a site marker.
Authoring hints stay in this skill. `style` is ruff only.

## Next-step pointers

| Came here from… | After audit, next is… |
|---|---|
| `review-ml-experiment` / `model-ml-pipeline` (implement loop) | → Return. This audit execution may already materialize its notebook. The caller runs `python -m skore_skills loop notebooks --name <name>` as a freshness gate before record-outcome, then site build and `git end-turn --stage implement`. |
| User free-text ("audit baseline", "re-audit target-encoding") | → Surface metrics, propose idea upkeep, then own the close (see § End of turn) |

The implement loop dispatches audit **after evaluate and before
record-outcome**. The digest carries the checks summary and metrics
summary. G-AUDIT-FINDING is a separate normalized finding derived
from that digest. `manage-ml-backlog` record-outcome consumes both
and never dispatches audit back.

## Where things live — visual map

| Path | Durability | Who writes it | What it holds |
|---|---|---|---|
| `audit/<name>.py` | **Durable** (in git) | This skill, once per experiment | The bare-expression cells using `open_project(PROJECT_ROOT)`. Source of truth. Not executed by the agent. The site notebook is this file with empty outputs |
| `scratch/audit/<name>/audit.md` | Ephemeral (gitignored) | `materialize.py` | `repr` of the checks display and the metrics frame. `audit finding` parses this |
| `scratch/results/<name>/materialize.py` | Ephemeral (gitignored) | Evaluate, from `evaluate-ml-pipeline/templates/materialize.py` | The only `experiment.run`. Writes `report.html`, `report.txt`, `id.txt`, `checks.html`, `metrics.html`, and the Method viewer |
| `scratch/results/<name>/report.html` `report.txt` `locator.txt` `id.txt` `pipeline.svg` `pipeline/` | Ephemeral (gitignored) | Evaluate `materialize.py`, then the agent writes `locator.txt` from `id.txt` | Full-report viewer, text fallback, locator, DataOp graph and report |
| `scratch/audit/<name>/materialize.py` | Ephemeral (gitignored) | This skill, from `templates/materialize.py` | Re-opens the report via `open_project(PROJECT_ROOT)`. Writes checks, metrics, `audit.md`, and extra viewers, plus `accessors.txt` |
| `scratch/audit/<name>/accessors.txt` | Ephemeral (gitignored) | `materialize.py` | `help()` trees. Additional report view labels come from the `Displays` groups here, not from the notebook |
| `scratch/results/<name>/checks.html` `metrics.html` and extra `<slug>.html` / `.png` | Ephemeral (gitignored) | `materialize.py` | Per-item viewers the site embeds under `## Results`. The digest already carries the text, so no extra `.txt` is written here |
| Execution digest | Captured from CLI output or the digest path | CLI | Streamed or written digest — the agent reads this directly |

**Mnemonic:** `audit/` is *source* (in git); `scratch/audit/` and
stdout are *output*. Never copy `audit/<name>.py` under
`scratch/audit/`. `materialize.py` is the gitignored agent script.
Never commit anything under `scratch/audit/`.

## Read-only contract

The central rule (read-only against stored reports). Surfaced as the
first Stop condition below.

**Allowed in `audit/<name>.py`:**

- `open_project(PROJECT_ROOT)` — open the project configured in `.skore`.
- `project.summarize()` — list `(key, id)` pairs.
- `project.get(id)` — load a specific report by id.
- Every `report.*` accessor.
- Imports from `<pkg>` (read-only inspection).

**Forbidden in `audit/<name>.py`:**

- `skore.evaluate(...)`, `experiment.run(...)`, or `project.put(...)` —
  duplicates the report under the same key and pollutes `summarize()`.
- Snapshot writes (`write_text` of HTML, `locator.txt`,
  `report.txt`) and `help()` loops in `audit/<name>.py`. Those
  live in `scratch/audit/<name>/materialize.py`, which may write
  `scratch/results/<name>/` and `accessors.txt`.
- Writes to `data/`, `reports/`, or `src/<pkg>/`. The audit
  notebook is a viewer.
- Mutation of the loaded `report` that survives the cell (e.g.
  monkey-patching skore symbols).

The runner renders every cell's source + last-expression repr +
stdout to the digest. A forbidden call surfaces in the digest (as a
`put` row in a later `summarize()` cell, or as a `**error:**`
section). The contract is *visible*, not invisible.

Sibling read-only consumers (different output shapes, same
discipline): `scratch/<ts>_*.py` probes. `review-ml-experiment`
reads the digest as text and does not open the Project. See
`evaluate-ml-pipeline` § Stop conditions for the consumer rule.

## Stop conditions — read before anything else

- **Setup still pending.** Run `python -m skore_skills status`
  first. If `status.setup.pending` is non-empty and
  `status.skills.setup-ml-project` is true, load
  `setup-ml-project` and stop. Do not start this skill. When it
  returns, continue. Do not load it again on this turn. If that
  skill is not installed, name the pending pieces in one line
  and stop. Do not invent `git init`, scaffold, or `env init`.
  If `status.setup.env` or `status.setup.workspace` is
  `declined`, stop in one line. A declined `git` or `editable`
  is not asked again; continue.
- **No report → STOP.** Four-way pairing is hard: run
  `python -m skore_skills design consent --name <name>` (`ask` /
  `stop` → do not audit) + `experiments/<name>.py` + smoke pytest
  passed + a report under that key in the Project. If the report is
  missing, explain and stop. Do not call `skore.evaluate`,
  `experiment.run`, or `project.put`. Route to `evaluate-ml-pipeline`
  or `model-ml-pipeline`. Direct "audit baseline" uses this same gate.
- **Read-only against stored reports.** See § Read-only contract.
  Never `skore.evaluate(...)`, `experiment.run(...)`, or
  `project.put(...)` in an audit file.
- **`project.get(...)` is by id, not key.** For hub mode, read the
  id from `id.txt` / `project.summarize().frame()` or the URL printed
  by `put()`: `https://…/<workspace>/<project>/<type-plural>/<N>` →
  id is `skore:report:<type-singular>:<N>` (URL segment is plural; id
  uses the singular — drop the trailing `s`, e.g. `cross-validations`
  → `cross-validation`, `estimators` → `estimator`). Hardcode
  `REPORT_ID` in the audit file. For local mode, read
  `project.summarize().frame().index.get_level_values("id")` (which
  equals `experiment.id`) for the matching key row. A `KeyError` or
  `ValueError` from `get("<name>")` means the lookup shape is wrong
  (get is by id), not that the report is missing.
- **Symbol from memory is forbidden.** Any `skore` / `skrub` /
  `sklearn` symbol must come from `python -m skore_skills api get` *this turn*. Cache
  hits under `scratch/api/skore/<version>/` count (Shape 0); inline
  memory does not.
- **Agent feature missing → STOP and delegate.** If `ipython` /
  `ipython` aren't importable, do NOT fabricate audit outputs by
  writing `print()` calls as a workaround. Do NOT type
  `pixi add ...` / `uv add ...` yourself — install is owned by
  `add-python-package` § Agent feature. Request via
  `agent tools (ruff / ipython / ipykernel)` (binary: install / skip); resume only when
  add-python-package returns "ready".
- **Bare expressions, not `print()`.** The runner captures each
  cell's last bare expression via `result.result` and renders its
  `repr`. Wrapping in `print(repr(...))` lands in stdout instead of
  the output section; mixed and harder to scan. Use bare
  expressions; statement-only cells (variable binding) are fine.
- **One audit file per experiment name (four-way pairing).**
  Filename is `audit/<name>.py` (no `NN_` prefix, no `_v2`).
- **Executed artifacts go to `scratch/audit/<name>/`, NOT into
  `audit/`.** Durable artifact is `audit/<name>.py`; the rendered
  digest is ephemeral.
- **`audit/<name>.py` does not write snapshot files.** HTML,
  `locator.txt`, and `help()` trees are `materialize.py`. No writes
  to `data/` or `reports/`.
- **Don't filter warnings in audit cells.** No
  `warnings.filterwarnings(...)` unless the user explicitly asks
  — the runner streams cell stderr into the digest and that's
  signal. See `python -m skore_skills style` § Stop conditions.
- **Harness "no clarifying questions" hints do NOT waive
  agent tools (ruff / ipython / ipykernel).** Install gate fires regardless.
- **Post-hoc audit — required before ending the turn.** Walk every
  pre-flight row; surface unfilled Evidence cells.
- **The post-audit gate is mandatory.** After the first digest and
  every refresh, ask Additional report view / Custom query /
  Custom plot / Close audit in that exact order unless the user
  already explicitly closed the audit. The one execution may
  materialize a policy-enabled notebook and a stale-only site
  preview before this gate. No close-time conversion, git close,
  record-outcome, or dispatcher return before Close.

## Forbidden shortcuts

| Shortcut | Why it's wrong |
|---|---|
| `report = project.get(REPORT_ID); print(repr(report))` | Runner captures bare expressions via `result.result`, not stdout. `print(repr(...))` mixes stdout and output sections. Use `report` on its own line |
| `checks.frame()` instead of the bare `checks` Display | The Display `__repr__` already groups issues and tips with their codes and documentation URLs. `.frame()` flattens that into a table the agent then has to re-read, and drops the severity grouping the review mines |
| `project.get(KEY)` raised `KeyError` → re-run `evaluate` + `put` "to refresh" | Lookup shape is wrong (get is by id, not key). Hub: read the id from the URL printed by `put()`. Local: read `summary["id"]` for the matching key row. Never re-run `evaluate` + `put` to recover |
| Write `pixi add --feature agent ipython` directly from this skill | Install commands owned by `add-python-package`. This skill **requests**; it does not install |
| Dump the audit `.py` into `scratch/audit/<name>/` | The notebook stays in `audit/`. `materialize.py` is the only `.py` that belongs under `scratch/audit/<name>/`, and it is gitignored |
| Register a Jupyter kernel "to be safe" | Current runner is in-process; no kernel. Registering creates an orphan kernelspec |
| Add a fix-up cell that mutates `data/` or `reports/` | Audit files are read-only. State mutations belong in a `scratch/<ts>_*.py` probe or the experiment script |
| Hardcode `skore.Project(...)` in `audit/<name>.py` instead of `open_project(PROJECT_ROOT)` | Both `experiments/<name>.py` and `audit/<name>.py` open the project from `.skore` via `open_project(PROJECT_ROOT)` so mode switches stay in sync |
| Hub mode: insert `skore.login(...)` | `skore.login` is gone. `open_project(PROJECT_ROOT)` uses `host` and `workspace` from `.skore`. A missing key is `skore hub api-key generate` for that host and workspace |
| Implement-loop audit → write scratch probe first to "double-check metrics" | The audit IS the metric-extraction step. Scratch probes for metrics are the anti-pattern this dispatch replaces |
| `write_text` or a `help()` loop inside `audit/<name>.py` | The notebook is the human view. Copy `templates/materialize.py` to `scratch/audit/<name>/materialize.py` for HTML, the locator file, and `accessors.txt` |

## Pre-flight — emit before any audit-file write or execution

```
Pre-flight (audit-ml-pipeline):
- [ ] Experiment name confirmed: <name>
      Evidence: experiment show --name <name> & design consent proceed
                | "n/a — user invoked re-audit on existing experiment"
- [ ] Four-way pairing complete:
        project experiment <name>        — notes approved or in history
        experiments/<name>.py            — script
        tests/smoke/test_<name>.py       — smoke test (passing)
        audit/<name>.py                  — about to be written / refreshed
      Evidence: experiment show + ls / Glob on each path
- [ ] Report present in skore Project under key=<name>
      Evidence: project.summarize() this turn; row with
                key == "<name>" appears.
                "Run finished" is NOT sufficient.
- [ ] Agent feature available:
        run `ipython -c "print(0)"` and `ipython --version`
        through the project's composed dev environment
      Evidence: tool output of each
                Missing → STOP, delegate to add-python-package agent tools (ruff / ipython / ipykernel)
- [ ] API CLI consulted for skore symbols used:
      Project, summarize, get, report.checks.summarize, report.metrics.summarize
      Evidence: Read scratch/api/skore/<version>/<topic>.md (this turn)
                | Write the same (this turn)
                | "n/a — cache hit, file already on disk + Read this turn"
- [ ] Template copy + substitution decided:
        <pkg> → package name from src/<pkg>/
        <name> → experiment name (no NN_ prefix)
        <id> → backend report id (local: experiment.id; hub: URN)
      Evidence: Read templates/audit.py this turn before Write audit/<name>.py
- [ ] Read-only contract acknowledged: audit file contains
      open_project / summarize / get / report.* only — no evaluate, run, or put
      Evidence: explicit grep / Read confirmation of the drafted file
- [ ] Execution command shape confirmed:
        python scratch/audit/<name>/materialize.py
        notebooks true: notebook fill audit/<name>.py [--html]
      Evidence: command emitted in the response before running
- [ ] G-AUDIT-FINDING derived from the executed digest
      Evidence: issue/tip counts + ordered codes + optional metric
                context | explicit clean-checks value
- [ ] Check ideas created for fired issues/tips via experiment create
      (--source-id <experiment-id> --check-code <CODE>)
- [ ] Post-audit gate answered: additional view | query | plot | close
- [ ] Pre-flight re-emitted with evidence before final message.
      Evidence: this checklist appears in the end-of-turn summary.
```

## Before execution

After the four-way pairing, report lookup, agent feature, and API
checks are satisfied, emit 1–3 natural sentences immediately
before writing or running `audit/<name>.py`. Say that this is
**local read-only report materialization**, not retraining: it
opens the persisted Skore report, renders checks / metrics /
available views, and writes the digest under
`scratch/audit/<name>/` plus HTML viewers under
`scratch/results/<name>/`. Name the exact policy-matched
execution command.

Describe cost from facts: report loading and requested view
rendering, not model fits or full CV. Unless an observed duration
is already available, say timing depends on report size and
selected views and do not invent minutes. Emit this preview once
for the initial audit; refresh it only when Additional report
view / Custom query / Custom plot materially changes the work.
The run pauses at the existing post-audit gate before close.

Questions about what the report means are **LLM narrative work**
over the digest. For a fired check, read its documentation URL
and apply that page's recommendation. They do not call
`evaluate` or `put`. If any
mandatory gate is pending, preview the possible audit but do not
write or execute it.

## Audit file contract — overview

The audit file is **jupytext percent format** (`# %%`). Filename:
`audit/<name>.py` — name matches the experiment exactly (no `NN_`
prefix). Template: `templates/audit.py`.

### Substitutions

| Placeholder | Replaced with |
|---|---|
| `<pkg>` | The importable package name (from `src/<pkg>/`) |
| `<name>` | The experiment name (e.g. `target-encoding`, no `NN_` prefix) |
| `<id>` | The backend report id for `project.get(REPORT_ID)` (local: `experiment.id` / `summary.frame()` id; hub: `skore:report:<type-singular>:<N>`) |
| `<REPORT_LOCATOR>` | The normalized post-run locator handed off by evaluate. If absent, derive it from the selected id and backend rules below; never guess a URL |

Both `audit/<name>.py` and `scratch/audit/<name>/materialize.py` open
the configured project via `open_project(PROJECT_ROOT)` from
`skore_skills.project` (reading `.skore`), so they always open the
same Project the experiment wrote to.

### Cell sequence (what each cell does)

Brief outline; full anatomy with concrete examples →
`references/cell_anatomy.md`.

1. **Module docstring (markdown cell)** — what this file is, the
   read-only rule.
2. **Imports (code cell)** — `from <pkg> import PROJECT_ROOT`,
   `from skore_skills.project import open_project`.
3. **Open the Project (bare-expression cell)** — `project =
   open_project(PROJECT_ROOT)`; then `project` on its own line.
4. **List reports** — `summary = project.summarize()`; then `summary`.
5. **Load the report** — set `REPORT_ID` from `id.txt` /
   `summary.frame().index.get_level_values("id")` for the matching
   `key == "<name>"` row (hub: `"skore:report:<type-singular>:<N>"`,
   local: `experiment.id`), then `report = project.get(REPORT_ID)`,
   then `report` as the last expression. Do not write HTML or
   `locator.txt` in this cell. `materialize.py` does that (confirm
   `_repr_html_` with `api get`).
6. **Persisted report** — substitute the exact normalized locator
   from evaluate. For a direct audit, use the selected `REPORT_ID`
   and `policy.skore_mode`: local links `../reports/`; Hub uses the
   exact saved `put` URL (or a clearly labeled project link);
   MLflow uses an emitted run URL or records tracking URI +
   experiment id + run id. If no authoritative locator exists,
   write `n/a — backend did not expose a locator`. Do not call
   `put`, inspect private storage, or invent a frontend URL.
7. **Checks summary** — `checks = report.checks.summarize()`, then
   `checks` as the last expression. The stored report keeps no custom
   check: when `experiments/<name>.py` calls `report.checks.add`, do
   the same import and call first, in `audit/<name>.py` and in the
   `<CHECKS>` block of `materialize.py`. `materialize.py` writes
   `checks.html`. Its repr groups the walk by severity; every
   `issue` / `tip` line ends with the documentation URL. Read that
   page and apply its recommendation (custom `CSTM*` checks may
   have none).
8. **Metrics summary** —
   `metrics = report.metrics.summarize().frame(verbose_name=True, flat_index=False)`,
   then `metrics` last. `materialize.py` writes `metrics.html` from
   that frame. That frame is the only metrics table. Do not also
   paste its values into the experiment notes.
9. **Available report accessors** — not a notebook cell. Copy
   `templates/materialize.py` to `scratch/audit/<name>/materialize.py`
   and run it. It calls `help()` on `report.metrics`,
   `report.checks`, and any other namespace that exists
   (`inspection`, `data`, …) and writes the trees to
   `accessors.txt`. `help()` prints its tree and returns `None`.
   Skip a namespace that is absent. Do not call plot accessors
   here. Do not put the loop in `audit/<name>.py`.

That's the core template. Leave checks as a bare Display: editors
render `_repr_html_`, the runner records the `repr`, and
`.frame()` drops the severity grouping. Metrics are the frame
above, not that Display and not a second markdown table. Extra
Display cells are appended only after the user picks Additional
report view. Details: → `references/cell_anatomy.md`.

### The digest is the review's canonical source

The rendered digest at `scratch/audit/<name>/audit.md` is the
**single source of truth** for `audit finding` and
`review-ml-experiment`. `review-ml-experiment` reads the digest as
text (without re-opening the Project or calling `report.*`) to raise
design-gap ideas, while this skill creates one `aside` idea per fired
issue or tip check in the project journal.

The contract stays narrow: persisted-report locator + checks +
metrics summary. The review must not walk extra Display headings.
Do not put ROC / confusion-matrix / importance cells in the core
template. After Close-audit extras, those cells use their own
`## <title>` headings. If the user explicitly asks for a custom
figure that `accessors.txt` did **not** list, load
`plot-ml-figure` if installed **before writing the cell**; never
replace a skore Display. Save PNG (or HTML) and leave the figure
visible; never `plt.close` in the audit notebook.

## G-AUDIT-FINDING

After every successful audit execution, run
`python -m skore_skills audit finding --name <name>` (or pass the
digest path). Paste JSON `finding` **verbatim**. Do not rewrite
codes, counts, or the metric clause. Missing digest → JSON
`finding` is `n/a — audit digest unavailable`.

Extra Display cells do not change G-AUDIT-FINDING (re-run the
command; it still reads only checks + metrics).

Return G-AUDIT-FINDING verbatim with the digest and
G-REPORT-LOCATOR from `python -m skore_skills loop locator --name
<name>`. `manage-ml-backlog` writes the finding into
`experiment.notes`. Recompute it after every added view, query,
or plot because the digest is overwritten.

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
  - `conflict: "check"` (duplicate `(source_id, check_code)`) → that
    check idea was already raised; skip it cleanly.
  - `conflict: "name"` (duplicate `name`) → pick another readable slug
    and retry.
- After check ideas are created (and after **Close audit** on a direct
  audit, or when handing back), check
  `python -m skore_skills experiment list` and **propose upkeep**:
  discard ideas that are not relevant, promote promising ideas to the
  backlog, or run something already waiting in the backlog.

## Continue auditing

After the initial digest and every successful refresh, unless the
user already said to close, **AskUserQuestion** with one pick in
this exact order. None is recommended or preselected.

**Gate context.** Ahead of the question, state in 2–4 lines what
the answer authorizes and the facts it rests on — echoed inline
from this turn's digest (the checks and metrics just read, the
Display names in `accessors.txt`) — plus what each option
does. A file link is an addition, never the context.

| Label | Contract |
|---|---|
| Additional report view | Menu labels are **exactly** the names under the `Displays` group of this turn's `help()` trees in `scratch/audit/<name>/accessors.txt`. Confirm the picked name with `python -m skore_skills api get`. The list is task-dependent — a regression report has no `roc`. Omit anything the trees do not list; never show remembered Display names. Ask one pick before editing. |
| Custom query | Wait for one concrete read-only question about the loaded report. Append only the minimal accessor cells needed to answer it, in `audit/<name>.py` and in the materialize `<CALL>` block. Prefer a name from the trees when it answers the question. |
| Custom plot | Only when the trees have no Display for this chart. Load `plot-ml-figure` only if `status.skills.plot-ml-figure` is true; else one-line skip and return to this gate. Append the read-only plot to both files. `materialize.py` saves the figure under `scratch/results/<name>/`. |
| Close audit | Continue to the existing dispatched or direct close. |

Additional report view / Custom query / Custom plot all edit the
same durable `audit/<name>.py`, **below** `## Core audit complete`,
and the `<CALL>` block of `materialize.py`. After an edit: run
`style`, re-run `materialize.py` once, `notebook fill` when
notebooks are on, derive G-AUDIT-FINDING again with
`python -m skore_skills audit finding --name <name>` (from checks +
metrics only), then run `site build --if-stale` when site policy is
true and re-present this same gate. Do not run the close-time
`loop notebooks`, run `git end-turn`, record-outcome, or return to
the dispatcher before Close audit. The audit remains read-only
against reports: no `evaluate`, `experiment.run`, `put`, or
workspace-data mutation.

### Extra Display cells

Slug = the accessor name `accessors.txt` listed under `Displays`.
Do not invent slugs from docs memory.

1. Markdown cell `## <human title>` — not `## Checks summary` or
   `## Metrics summary`.
2. Code cell: call the accessor; confirm `_repr_html_` with
   `api get` on the returned Display. Last expression: the bare
   Display.
3. In `materialize.py` only, append that accessor to `EXTRA`. It
   writes `scratch/results/<name>/<slug>.html` from
   `_repr_html_()` when it exists. Only when it does not, save
   `<slug>.png` so the site can still embed a figure. Re-run
   `materialize.py`.
4. Failed or inapplicable accessors stay in `scratch/` probes.
   Do not add a Results subsection for them.

`manage-ml-backlog` turns each extra `<slug>` viewer (other than
`report`, `checks`, `metrics`) into a `###` Results heading with
`<!-- results-embed: <slug> -->`, summarizing it from the digest
cell that produced it.

## Execution contract — one execution

Before the first execution for an experiment, run
`python -m skore_skills review consent --name <name>`.
- `stop` — name the missing `report.html` and stop.
- `audit` — write `audit/<name>.py` and execute `materialize.py` once.
- `proceed` — digest exists. Do not execute unless the user
  explicitly asked to re-audit. A re-audit repeats the one
  policy-matched execution.

Copy `templates/materialize.py` to `scratch/audit/<name>/materialize.py`,
substitute `NAME`, `REPORT_ID`, and `LOCATOR`, and run it
once with the composed-dev Python from `env verify`. That run
writes the HTML viewers, `accessors.txt`, and `audit.md`. Do not
`cells run` the audit file and do not `notebook convert` it.
When `policy.notebooks` is `true`, then run:
```bash
python -m skore_skills notebook fill audit/<name>.py [--html]
```
Add `--html` only when site is also `true`. Fill writes an
output-free notebook and does not write the digest. When
notebooks is `null` or `false`, do not change policy and do not
fill. Then run:
```bash
python -m skore_skills audit finding --name <name>
```

The notebook does not contain the materialize writes. If site
policy is `true` and `export-ml-site` is installed, run
`python -m skore_skills site build --if-stale` after materialize
and before that gate. When the build ran, say the website has
been updated and paste the `file://` line from that output
verbatim. Do not name `html/experiments/<name>.html`.

Paste JSON `finding` verbatim. Read `audit.md`; do not derive it
from the notebook.

### Executed notebook

When notebook policy is true, `notebook fill` above owns the
output-free notebook on direct and dispatched paths. The caller
runs `python -m skore_skills loop notebooks --name <name>`
and obeys `convert` by filling, not by kernel-executing. Naming
`notebook fill` is not that close. A current source fingerprint
makes that gate skip; a changed source fills again as a safety
net.

On a direct close, run the notebook gate in § End of turn before
record-outcome. The audit has no page of its own. Site build
embeds `audit/<name>.nb.html` under the experiment page's
`## Notebooks` section, after the evaluation notebook, whenever
that file exists. Do not add `<!-- results-embed: audit -->`. A
marker does not create the viewer, and a missing `.nb.html`
omits it.

### Re-execution semantics

- Editing the audit file's source (adding a metric accessor or extra
  Display) → re-execute `materialize.py`. The digest is regenerable.
- `scratch/audit/<name>/` is **overwritten on every execution**. No
  version history; the source `.py` + git history is the audit trail.

## Four-way pairing rule

Extends `setup-workspace`'s pairing rule to four artifacts sharing the
same readable `<name>` (no `NN_` prefix):

```
project journal experiment <name>    — notes & status in skore Project
experiments/<name>.py                — script
tests/smoke/test_<name>.py           — smoke test
audit/<name>.py                      — audit  ← this skill
```

Identical names, 1:1. By the time the experiment is in `history`,
all four exist.

## Dispatching in and out

### Called from

| Caller | When |
|---|---|
| `review-ml-experiment` | When review consent is `audit`, before design-gap ideas |
| `model-ml-pipeline` | Does not load this skill; it loads `review-ml-experiment` |
| `evaluate-ml-pipeline` | Standalone evaluate may run audit before its close |
| User free-text | "audit baseline", "show me what target-encoding did", "re-audit baseline" — resolves directly |

### Calls into

| Callee | Why |
|---|---|
| `python -m skore_skills audit finding` | After audit execution. Paste JSON `finding` verbatim |
| `python -m skore_skills experiment create` | Create one `aside` idea per fired issue or tip check (`--source-id <experiment-id> --check-code <CODE>`) |
| `python -m skore_skills loop locator` | G-REPORT-LOCATOR from `locator.txt` or the audit file |
| `python -m skore_skills loop artifacts` | Direct-audit close: `record` before the notebook gate |
| `python -m skore_skills loop notebooks` | Before record-outcome. Obey `convert`; `skip` continues |
| `add-python-package` | When `ipython` is missing |
| `manage-ml-backlog` (record-outcome mode) | End of turn on a direct free-text audit — hands over the digest so `experiment.notes` gets updated |
| `python -m skore_skills style` | After writing / editing `audit/<name>.py` — bundled `ruff.toml` carries `audit/**` per-file ignores. Ruff only; it does not rewrite comments. Do not write workflow/process prose in the audit file |

## End of turn

**Dispatched** (`review-ml-experiment`, `model-ml-pipeline`,
`evaluate-ml-pipeline`, or `manage-ml-backlog` this turn), after
**Close audit**: run
`python -m skore_skills audit finding --name <name>` and
`python -m skore_skills loop locator --name <name>`. Return the
digest, JSON `finding`, JSON `locator`, created check-idea names,
and an optional headline to that caller. Stop. Do not run
record-outcome, the close-time `loop notebooks`, another site build,
`git end-turn`, or triage here. The live execution/preview above
is not repeated. When the caller is `model-ml-pipeline` or
`evaluate-ml-pipeline`, tell it to run
`python -m skore_skills loop notebooks --name <name>` and obey
`convert` with `notebook fill` before record-outcome. That gate
continues on `skip`. `record` is `loop artifacts`, not the
notebook gate. Then `site build` and that caller's
`git end-turn` (`--stage implement` from model, `--stage
evaluate` from evaluate). Naming the fill commands is not the
close. Filling only the audit file does not finish that close. Do
not paste the direct-audit close as a preview of what the
dispatcher will run.

**Direct free-text audit, after Close audit:** this skill owns the
close. Do not start it before Close audit. Run
`python -m skore_skills loop artifacts --name <name>` first
(`record` expected). `record` is that command's action, not the
notebook gate. Then this order. Do not reorder it.
`loop notebooks` continues only on `skip`.

1. `python -m skore_skills loop notebooks --name <name>`. Treat
   JSON `action` as authoritative. Do not record-outcome,
   `site build`, or `git end-turn` while `action` is `convert`.
   `not_evaluated` does not convert.
2. On `convert`, run `notebook fill` for every `experiments/`
   or `audit/` source, with `--html` when `html` is true. Do
   not `notebook convert` those files. Fill does not `put`.
   Re-run the matching `materialize.py` first only when that
   human call changed since the run that wrote the current
   artifacts. Re-run step 1 until `action` is `skip`. Missing
   jupytext / nbformat → one-line skip naming
   `add-python-package`; do not fail the audit, do not
   `pixi add`.
3. Load `manage-ml-backlog` in **record-outcome mode** only
   if `status.skills.manage-ml-backlog` is true and hand it the
   digest, G-AUDIT-FINDING, and that locator. Missing skill →
   one-line skip; do not edit `experiment.notes` here. That mode
   records and returns; it does not re-dispatch this skill. Never
   mark complete while smoke is red.
4. `site build` only when `policy.site` is true and
   `export-ml-site` is installed:
   `python -m skore_skills site build --if-stale`. If it errors with
   `mkdocs-material is required`, load `add-python-package` for
   `mkdocs-material` (agent) and build once more. Do not
   `pixi add` / `uv add`. Name a build error; do not fail the
   audit.
5. User-facing close. The message is 2–6 sentences from Checks +
   Metrics. Do not invent a metric or paste the digest. When check
   ideas were created, propose upkeep (discard irrelevant ideas,
   promote promising ones to backlog, or run an existing backlog
   item). When step 4 succeeded, say the website has been updated
   and paste the `file://` line from that output verbatim. Do not
   name `html/experiments/<name>.html`. When the site was not built,
   do not claim it was updated. Then JSON `locator` from step 2
   verbatim (local: also the absolute `reports/` path), then
   G-AUDIT-FINDING. Index strings, not the narrative.
   Dispatched audit never writes this message.
6. `python -m skore_skills git end-turn --stage evaluate`. The
   audit continues the evaluate stage; there is no `audit` stage.
   If JSON `action` is `invoke`, load `persist-ml-git` only if
   `status.skills.persist-ml-git` is true and stop; that skill
   returns to triage. If persist is missing, name the pending
   `staged` paths and stop. Otherwise load `triage-ml-task` only
   if `status.skills.triage-ml-task` is true; else stop. Do not
   run `git commit` in this skill.

## Failure modes and recovery

Quick lookup; detailed recovery steps in `references/failure_modes.md`.

| Symptom | Cause | Fix |
|---|---|---|
| `project.get(key)` raises `KeyError` / `TypeError` | Lookup by key, not id; local vs hub shape differs | → `references/failure_modes.md` § "`project.get(key)` raises" |
| `ModuleNotFoundError: No module named 'IPython'` | Agent feature not installed | Delegate to `add-python-package`; never `pip install` here |
| Cell renders as `<Display object at 0x…>` | skore too old to give the Display a text repr | Add `.frame()` to that cell only; leave the rest bare |
| `AttributeError` for a `report.*` accessor | Symbol from memory; skore version drift | → `references/failure_modes.md` § "AttributeError" |
| `RuntimeError: No report under key=...` | `put()` landed in a different Project | → `references/failure_modes.md` § "wrong Project" |
| Report differs across runs with unchanged source | Non-deterministic step / different data slice | Not a bug here; surface to user |
| Hub mode: `RuntimeError: No API key found` | No key for this host and workspace | → `references/failure_modes.md` § "No API key" |
| Hub mode: `ValueError` about `host` | `host=` omitted and `SKORE_HUB_URI` unset | → `references/failure_modes.md` § "missing host" |
| Hub mode: report missing in `summarize()` after `put()` | Wrong hub workspace OR no read access | → `references/failure_modes.md` § "report missing" |

## What this skill does NOT do

- Open or write the skore Project's reports (`evaluate-ml-pipeline`).
- Install `ipython` (`add-python-package` owns).
- Raise design-gap ideas from experiment notes (`review-ml-experiment`
  owns that) or promote/discard ideas (`manage-ml-backlog` owns
  triage, though this skill proposes upkeep after creating check
  ideas).
- Update `experiment.notes` on the audited run directly. At end of
  turn, dispatch `manage-ml-backlog` record-outcome mode instead.
- Run pytest / smoke tests (`smoke-test-ml-pipeline`).
- Render commits or PRs.
- Decide *which* metrics matter — the cells are filled per task,
  but judgment about what matters is the user's, in the experiment
  notes.

## Companion skills

| Skill | Relationship |
|---|---|
| `manage-ml-backlog` | Downstream record-outcome and upkeep consumer; never dispatches audit from record-outcome mode |
| `review-ml-experiment` | Loop caller. Parses the digest and experiment notes to create design-gap `aside` ideas. Never opens the Project |
| `evaluate-ml-pipeline` | Producer side. The experiment file holds the `experiment.run` call; `materialize.py` is the only run |
| `setup-workspace` | Workspace layout; four-way name pairing |
| `add-python-package` | Agent feature install (agent tools (ruff / ipython / ipykernel)). This skill requests; that skill installs |
| `python -m skore_skills api get` | skore symbol lookups, including `help` and extra Display methods. Cache hits first |
| `plot-ml-figure` | Custom plot gate only when `accessors.txt` has no Display |
| `python -m skore_skills style` | ruff after writing/editing `audit/<name>.py` |
| `choose-python-library` / `python -m skore_skills env stack` | Agent tools (`ipython`, `ipykernel`) live under the agent feature |

## Templates and assets

- `templates/audit.py` — per-experiment audit file skeleton. Copy
  + substitute; don't rewrite from memory. Bare displays only.
- `templates/materialize.py` — the only audit run. Copy to
  `scratch/audit/<name>/materialize.py`. Writes the HTML
  viewers, `accessors.txt`, and `audit.md`.


## Need a package?

When an import is missing, load `add-python-package` if
`status.skills.add-python-package` is true. That skill owns
`env add` and the unmanaged ask. Do not run `env add` here.
If the skill is not installed, name the package and stop.

## References (load on demand)

- `references/cell_anatomy.md` — concrete cell examples (right /
  wrong shapes), core sequence, why checks stay a bare Display
  and metrics use `frame(verbose_name=True, flat_index=False)`,
  extra Display snapshot contract, bare-expression rules.
- `references/runner_internals.md` — leftover runner internals
  (IPython, Agg). Prefer `--help` / the package docstring.
- `references/failure_modes.md` — detailed recovery for every
  symptom in § Failure modes.
