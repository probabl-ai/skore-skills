---
name: audit-ml-pipeline
description: >
  Audit a persisted skore report read-only and produce a reusable digest.
  Run `materialize.py` once in a cell. Never call `skore.evaluate` or
  `project.put`.

  TRIGGER when a completed run needs an audit, the user asks to audit, show,
  or re-audit an experiment, or they want a narrative of a past experiment.

  STOP when there is no report. Also stop for raw-data exploration or
  sourcing a future experiment.

  HOW TO USE: resolve the report ID with `sk report list`; read `templates/materialize.py`;
  run it once; then the continue-or-close gate. Resolve skore symbols with
  Python inspection. The experiment of the journal (same id as the report) holds
  the question and the design. Missing design/source limits interpretation, not
  report access.
metadata:
  role: helper
  modelTier: medium
---

# Audit ML Pipeline

Per-experiment, human-readable narrative of a skore report. `materialize.py` prints the digest in
one cell run. Read-only against the skore Project. This is an ordinary skill, not an isolated
subagent.

## Human-facing prose

Audit markdown cells and `#` comments describe **this** report's findings — not the skills
framework, the CLI, or the command that produced an output. Questions, replies, and the close
narrative use the same data-science language — not skill ids, `G-*` names, or the CLI. Do not put API
tutorials, version floors, or locator recipes in the audit narrative. Authoring hints stay in this
skill.

## Next-step pointers

| Came here from…                            | After audit, next is…                                      |
| ------------------------------------------ | ---------------------------------------------------------- |
| `evaluate-ml-pipeline`                     | → Return the digest and report ID after Close audit        |
| User free-text ("audit 02", "re-audit 04") | → Surface metrics, then own the close (see § End of turn)  |
| Re-run of an existing experiment           | → Audit the new report ID; surface diff if metrics changed |

The digest carries the checks summary as fenced JSON and the metrics summary as a Markdown table.
Keep it as a markdown cell (`sk cell add --markdown`), including the report ID, scope, findings,
limitations, and evidence references. Tables you add, such as a custom query result, are Markdown
pipe tables (written by hand: `DataFrame.to_markdown` needs tabulate), never column-padded text. Proposed follow-ups remain
suggestions.

## Read-only contract

The central rule. Surfaced as the first Stop condition below.

**Allowed in audit:**

- `skore.Project(...)` — open the project this experiment wrote to.
- `sk report list`, `sk report get <id>`, and `sk show <component> --prop report=<id>`.
- `project.summarize()` — list `(key, id)` pairs.
- `project.get(id)` — load a specific report by id.
- Read-only `report.*` accessors using stored results.
- Markdown cells for the digest and requested views.

**Forbidden in audit:**

- `skore.evaluate(...)` — duplicates the report under the same key and pollutes `summarize()`.
- `project.put(...)` — same.
- `fit`, `report.checks.add`, or forcing missing checks to run.
- Writes to source data or pipeline source. The audit is a viewer.
- Mutation of the loaded `report` that survives the call (e.g. monkey-patching skore symbols).
- `sk report delete`. Deleting a report is the user's decision.
- Running an experiment cell again to obtain its report.

These instructions are not an enforced read-only security boundary.

## Stop conditions — read before anything else

- **No report → STOP.** If the report is missing, explain and stop. Do not `skore.evaluate` /
  `project.put`. An existing report does not require a design, script, or smoke cell. Read
  design, comparison choices, and EDA when available; missing context limits conclusions, not
  inspection of the available report.
- **Read-only against the skore Project.** See § Read-only contract. Never `skore.evaluate(...)` or
  `project.put(...)` in an audit.
- **`project.get(...)` is by id, not key.** Read the authoritative ID from the evaluation result or
  `project.summarize().frame()`, or `sk report list --key <key> --json`. Ask with `sk ask`
  when the match is ambiguous. A `KeyError` from
  `get("<stem>")` means the lookup shape is wrong (get is by id), not that the report is missing. Do
  not invent IDs or derive a URL from an assumed backend shape.
- **Symbol from memory is forbidden.** Any `skore` / `skrub` / `sklearn` symbol must come from
  `inspect.signature`, `help`, or an accessor's `help()` via `sk kernel probe` or `sk kernel inspect`
  (never a session cell) against the installed library _this turn_. A matching API result counts.
- **Don't filter warnings in audit.** No `warnings.filterwarnings(...)` unless the user explicitly
  asks — stderr is signal.
- **Post-hoc audit — required before ending the turn.** Walk every pre-flight row; surface unfilled
  Evidence cells.
- **The post-audit gate is mandatory.** After the first digest and every refresh, ask Additional
  report view / Custom query / Custom plot / Close audit in that exact order unless the user already
  explicitly closed the audit. No dispatcher return before Close.

## Forbidden shortcuts

| Shortcut                                                                      | Why it's wrong                                                                            |
| ----------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------- |
| `project.get(KEY)` raised `KeyError` → re-run `evaluate` + `put` "to refresh" | Lookup shape is wrong (get is by id, not key). Never re-run `evaluate` + `put` to recover |
| Add a fix-up call that mutates source data or a report                        | Audit is read-only; changes require separate approved work                                |
| Reconstruct the Project under another name or workspace                       | Use the kernel's `project`; reports of other projects are not this experiment's           |
| Write a probe first to "double-check metrics" by rerunning evaluation         | The audit IS the metric-extraction step. Evaluation is not report inspection              |
| Call `report.checks.summarize()` to fill missing checks                       | The public accessor can run uncached checks; report their absence instead                 |

## Pre-flight — emit before any audit write or run

```
Pre-flight (audit-ml-pipeline):
- [ ] Report ID confirmed; ambiguous matches resolved
      Evidence: saved evaluation result or project.summarize()
- [ ] The kernel's `project` used
- [ ] Relevant design/framing/EDA read when available; missing context named
- [ ] Installed APIs consulted for skore symbols used
- [ ] Read `templates/materialize.py`
- [ ] Read-only contract acknowledged: summarize / get / stored report evidence
      only — no fit, evaluate, put, checks.add, or missing-check computation
- [ ] Run command shape confirmed: `sk cell add --run`
- [ ] Findings derived from the digest the cell printed
      Evidence: issue/tip counts + ordered codes + optional metric
      context | explicit clean-checks value | stored checks unavailable
- [ ] Post-audit gate answered: additional view | query | plot | close
- [ ] Pre-flight re-emitted with evidence before final message
```

## Before the run

After report lookup and API checks are satisfied, emit 1–3 natural sentences immediately before
writing or running the audit. Say that this is **read-only report materialization**, not
retraining: it opens the persisted Skore report and prints checks / metrics / available views as a
digest. Name the report ID.

Describe cost from facts: report loading and requested view rendering, not model fits or full CV.
Unless an observed duration is already available, say timing depends on report size and selected
views and do not invent minutes. Emit this preview once for the initial audit; refresh it only when
Additional report view / Custom query / Custom plot materially changes the work. The run pauses at
the existing post-audit gate before close.

Questions about what the report means are **LLM narrative work** over the digest. For a fired check,
use its supplied documentation and recommendation. Cite documentation URLs without claiming to have
read pages you did not fetch. They do not call `evaluate`
or `put`. If report lookup or a required pre-run choice is pending, preview the possible audit
but do not write or run it.

## Audit contract — overview

1. **Open the Project** — the kernel's `project` (`mode="sk"`) is already defined.
2. **List reports** — `summary = project.summarize()` or `sk report list --json` when the ID
   needs resolution.
3. **Load the report** — `report = project.get(REPORT_ID)`. A report saved by a journal run has the
   id of its experiment: `project.experiments.get(REPORT_ID)` gives its `question` and its `notes`
   (the approved design). Ground the narrative in that question. A `KeyError` means the report was
   saved outside the journal: say the design is not recorded.
4. **Persisted report** — use the selected `REPORT_ID` and the `Consult your report at …` URL that
   `project.put` printed, if available. Otherwise write `n/a — no locator`. Do not call `put` or
   invent a URL. Show the report with `sk show report-summary --prop report=<id>`.
5. **Checks summary** — checks computed during evaluation should already be stored. Skore has no
   cached-only public summary: `summarize()` can run missing checks. The adapted materializer
   reads `_check_results_cache` when available. This is version-specific; if absent, say stored
   checks are unavailable, not passed. Preserve codes, severity, counts, and documentation
   references. Do not call report repr/HTML paths that can force checks to run.
6. **Metrics summary** —
   `metrics = report.metrics.summarize().frame(verbose_name=True, flat_index=False)`. That frame is
   the only metrics table. Do not also paste its values into the experiment notes.
   `sk show report-metrics --prop report=<id>` shows the same table to the human. When the
   project has goals, `sk goal evaluate --json` says which ones this report meets. Preserve
   per-fold/per-output detail and uncertainty; do not choose a winner from incomplete evidence.
7. **Available report accessors** — call `help()` on `report.metrics`, `report.checks`, and any
   other namespace that exists (`inspection`, `data`, …). `help()` prints its tree and returns
   `None`. Skip a namespace that is absent. Do not call plot accessors here. Additional report view
   labels come from these trees, not memory.

### The digest is the review's canonical source

The printed digest is the **single source of truth** for later interpretation. Read it as text; do not
re-open the Project or run probes merely to extract metrics already present in the digest.

The contract stays narrow: persisted-report locator + checks + metrics summary. The review must not
walk extra Display headings. Do not put ROC / confusion-matrix / importance views in the core
template. Extras use their own `## <title>` headings. Never replace a skore Display with a custom
plot.

Do not rewrite codes, counts, or the metric clause. Missing digest means
`n/a — audit digest unavailable`. A failed check is not itself a performance metric, and a high
score does not establish that validation matches deployment.

## Continue auditing

After the initial digest and every successful refresh, unless the user already said to close,
`sk ask` with one pick in this exact order. None is recommended or preselected.

**Gate context.** Ahead of the question, state in 2–4 lines what the answer authorizes and the facts
it rests on — echoed inline from this turn's digest (the checks and metrics just read, the Display
names in the accessor help) — plus what each option does. A file reference is an addition, never the
context.

| Label                  | Contract                                                                                                                                                                                                                                                                                                              |
| ---------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Additional report view | Menu labels are **exactly** the names under the `Displays` group of this turn's `help()` trees. Confirm the picked name with Python inspection. The list is task-dependent — a regression report has no `roc`. Omit anything the trees do not list; never show remembered Display names. Ask one pick before the run. |
| Custom query           | Wait for one concrete read-only question about the loaded report. Append only the minimal accessor calls needed to answer it. Prefer a name from the trees when it answers the question.                                                                                                                              |
| Custom plot            | Only when the trees have no Display for this chart. Load `plot-ml-figure` and use stored evidence. Display the figure in a cell.                                                                                                                                                                                      |
| Close audit            | Continue to the existing dispatched or direct close.                                                                                                                                                                                                                                                                  |

A typed answer is the human's own instruction for this stage: follow it as you would the option
it is closest to, and when it names a Display, confirm the exact name from this turn's `help()`
trees with a follow-up ask instead of guessing.

A query or plot already named by the user counts as their selection; do not ask for it again.
Additional report view / Custom query / Custom plot add new cells linked to the same report ID,
**below** `## Core audit complete` in the narrative. Re-present this same gate. Do not return to the
dispatcher before Close audit. The audit remains read-only: no `evaluate`, no `put`, and no
source-data mutation. Some diagnostics trigger new computation; inspect the API and ask before work
beyond the agreed report inspection. Never fit or evaluate here.

### Extra Display views

Slug = the accessor name listed under `Displays`. Do not invent slugs from docs memory.

1. Markdown `## <human title>` — not `## Checks summary` or `## Metrics summary`.
2. Call the accessor; confirm `_repr_html_` with Python inspection on the returned Display.
3. Display the Display (its HTML repr when available) in a cell. Where a component exists, prefer it:
   `sk show roc-pr-confusion --prop report=<id>` (classification), `sk show prediction-error
   --prop report=<id>` (regression), `sk show table-report --prop report=<id>`, `sk show
   checks-summary --prop report=<id>`. Both `--prop dataSource=train|test` and
   `--prop splitIndex=<n>` select a view.
4. Failed or inapplicable accessors stay diagnostic failures. Do not add a Results subsection for
   them.

## Run contract — one run

Read `templates/materialize.py`, supply the report ID, and run it once with `sk cell add --run`.
If the result is `running`, poll `sk cell output <id> --wait 60`. If a digest already exists for this report and
requested scope, reuse it and keep the continuation gate. Only an explicit request to regenerate
that digest repeats the one run.

Check results were stored with the report; this read uses them. Missing entries are not evidence of
passed checks. Read the digest; do not derive it from a script that has not run.

### Rerun semantics

- A new evaluation → a new report ID. Re-audit that ID rather than silently treating a same-named
  key as the latest report.
- Adding a metric accessor → run that requested extension. The digest is regenerable.
- Add new cells with explicit report ID and scope; keep earlier evidence intact.

## End of turn

**Dispatched**, after **Close audit**: return the digest, report ID, and an optional headline to
that caller. Stop. The run above is not repeated.

**Direct free-text audit, after Close audit:** this skill owns the close. Do not start it before
Close audit. The message is 2–6 sentences from Checks + Metrics. Do not invent a metric or paste the
digest. Return the report ID and the digest cell id. The run already recorded the outcome in the
journal history. Then load `manage-ml-backlog` if available, to offer to turn the check issues and
the untested design gaps into ideas. Audit itself writes nothing to the journal.

## Loading a report that references custom code

A report built with a custom splitter/metric/estimator is persisted **by import reference**. If the
defining module isn't importable in the kernel (authored elsewhere, absent from the environment),
`project.get(REPORT_ID)` fails while deserializing with e.g.
`AttributeError: module 'workshop_customs' has no attribute
'DateTimeSplit'`. That is a read
limitation, not a missing report.

Read it tolerantly: for a named module, write a **stub** module into a scratch folder, put it on
`sys.path`, import it, then load; for code defined in another kernel's `__main__`, set placeholder
attributes on `__main__` and retry. The stub's `__getattr__` resolves and names the custom symbols but returns placeholders.
**Only trust stored values** — a recomputed custom metric is a placeholder, not the real number.
Full recipe: `references/tolerant-read.md`.

## Failure modes and recovery

Quick lookup; detailed recovery steps in `references/failure_modes.md`.

| Symptom                                                                           | Cause                                                      | Fix                                                                                                                                            |
| --------------------------------------------------------------------------------- | ---------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------- |
| `project.get(key)` raises `KeyError` / `TypeError`                                | Lookup by key, not id                                      | Resolve the authoritative report ID                                                                                                            |
| `AttributeError` for a `report.*` accessor                                        | Symbol from memory; skore version drift                    | Inspect the installed API                                                                                                                      |
| Report differs across runs with unchanged source                                  | Non-deterministic step / different data slice              | Not a bug here; surface to user                                                                                                                |
| Report missing in `summarize()` after `put()`                                     | Another project or workspace                               | Check `sk report list --json` and the project name                                                                                             |
| `AttributeError: module 'X' has no attribute 'Y'` when `project.get` deserializes | Custom class defined in a module not present in the kernel | Read tolerantly with a stub module or `__main__` placeholders; treat recomputed custom metrics as placeholders — `references/tolerant-read.md` |
| Stored checks unavailable                                                         | No persisted cache in this report/version                  | Report the limitation; do not compute missing checks                                                                                           |

## What this skill does NOT do

- Write the skore Project's reports (`evaluate-ml-pipeline`).
- Install packages.
- Run smoke tests (`smoke-test-ml-pipeline`).
- Decide _which_ metrics matter — the views are filled per task, but judgment about what matters is
  the user's, in the experiment notes.

## Templates and assets

- `templates/materialize.py` — the only core audit run. Prints the digest.
- `references/failure_modes.md` — detailed recovery.
