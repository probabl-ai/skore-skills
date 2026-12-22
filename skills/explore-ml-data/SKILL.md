---
name: explore-ml-data
description: >
  Explore the dataset before designing any model. A few cells show a TableReport
  per table family and target figures, and print target and leakage facts; then
  record them in a markdown cell. Never design the model, fit a learner, or
  modify raw data.

  TRIGGER when the user asks to explore, profile, or understand the data; a data
  source changed; they want to refresh a supplied EDA; or a leakage question
  arises on the raw table.

  STOP when there is no data file (send to triage), the request is not
  raw-data exploration, or an EDA for the same data files exists with no
  refresh request and no methodology concern.

  HOW TO USE: infer or ask the targets, ask the grouping for several files, load
  `plot-ml-figure`, run the cells, then ask the five-option continuation board,
  including Close.
metadata:
  modelTier: medium
---

# Explore ML Data

One exploratory data analysis of the data files the user named: a table report per table family,
figures, printed facts, and a short markdown cell (the data analysis note) that records them. Every
output is a cell output; the session keeps them.

## Human-facing prose

The data analysis note, markdown cells, and `#` comments describe **this** dataset — not the skills
framework or the tool that produced an output. Questions, replies, and the close narrative use the
same data-science language — not skill ids or `G-*` names. Name cells by id in inline code; the
user reads reports and figures in the timeline. Authoring hints stay in this skill.

## Outputs

| Output             | Audience                                                 |
| ------------------ | -------------------------------------------------------- |
| raw data files     | User-owned, **read-only**                                |
| EDA cells          | Human — the source of the EDA, rerunnable in order       |
| figure outputs     | Human — figures for implications, never glance           |
| TableReport output | Human + harness — one per family                         |
| data analysis note | Human + later modelling — inputs, findings, implications |

`templates/materialize.py` displays `skrub.TableReport(frame)` per family; it shows column
statistics, associations, and the first and last rows in the timeline. The printed `EDA facts:`
line gives the harness the numbers.

TableReport owns dtypes, missingness, univariate distributions, cardinality, and top pairwise
associations. Extra cells cover duplicates, each target's distribution, feature-vs-target, and
leakage candidates. Sibling targets are not features. Do not duplicate TableReport in extra cells.

Details: `references/cell_anatomy.md`. Extra recipes: `references/extra_analyses.md`.

## Next-step pointers

| You came here for…                   | → next                                                           |
| ------------------------------------ | ---------------------------------------------------------------- |
| First EDA (triage or free-text)      | → run the cells, write the note; then the five-option board      |
| Continuation pick                    | → pre-defined option, query, or describe a plot; no end-turn yet |
| Close this stage                     | → user-facing close; `triage-ml-task` if available               |
| Methodology concern while EDA exists | → skip the re-run question; Keep exploring § Named concern       |
| Changed data source or "also plot X" | → run again; a new data analysis note                            |

## Stop conditions

- **Data files.** Read the paths the user named in the session. Ask for a path with `sk ask` when
  none is named. No data file → say so in one line and return to `triage-ml-task` if available.
- **Read-only raw data.** Never clean, rewrite, or re-save the user's files. Never tell the user to
  drop a column or file (“drop it”). Leakage stays Open questions. Cleaning belongs in
  `build-ml-pipeline`.
- **Existing analysis.** If the session has a data analysis note for the same data files, or the
  project context of the journal (`project.journal()["context"]`) records one from another session,
  say the analysis exists and use `sk ask`: keep it or run exploration again. Do not run again
  until the user accepts. A refresh request already accepts. A named methodology concern skips this
  question. EDA is optional: never ask whether to run or skip it, and never require it before
  modeling.
- **Every ask carries its context.** Before any `sk ask` in this skill, state in 2–4 lines what the
  answer authorizes, the facts it rests on — echoed inline, e.g. the file names, the candidate
  columns, the proposed family slugs — and what each option does. A file reference is an addition,
  never the context.
- **Targets.** Infer them from the session or the user prompt when the columns are obvious,
  including every named output. Otherwise `sk ask` with `multiSelect` (column names plus "no
  target yet") and **stop** — write no cell yet. "no target yet" is exclusive. Do not list
  feature-vs-target / leakage as always-on next steps. A numeric column with many distinct values is
  regression. A column with few labels, or non-numeric labels, is classification. One column → that
  one target snippet. Two or more regression columns are one multi-output regression: append
  `templates/target_multioutput_regression.py` once. Several classification columns, or a mix of
  classification and regression, are not a joint model skore can report: record each column and its
  task, and do not append that snippet. After “no target yet” or Decline → `TARGETS = []`.
  TableReport + duplicates only.
- **No train/test split.** Framing owns that choice later. Do not split during EDA. If the files
  already are a training table and a test table, name both in the summary and do not concatenate
  them. Exploration does not choose the evaluation. Leakage cells are qualitative flags on the raw
  family that holds every target. Further families get the TableReport and duplicates from
  `templates/materialize.py` only — no leakage / target / bivariate cells on a
  family that does not hold the targets. Do not save a joined modeling table.
- **Families before the cells.** More than one data file → `sk ask` grouping (none
  recommended): Use a proposed grouping / Profile every file separately / I will describe the
  grouping. Propose clusters from extension, name pattern, or a header/schema peek with
  `pd.read_csv(..., nrows=5)`; generic slugs (`family_a`). Inventing families
  means writing them before the answer, not proposing those slugs in the ask. One file → skip this
  ask.
- **Inspect new symbols** with `sk kernel probe` or `sk kernel inspect` (never create a cell for
  API lookups). Table report keys drift — `.get(...)`.
- **One pass.** `templates/materialize.py` plus the cell templates that apply,
  repeated per confirmed family where the templates say so. Do not add extra histograms,
  `sns.heatmap` / association matrices, unique-ratio (`n_unique()/n`), column-dicts, or
  `report.json()` prints. The duplicate count lives in the printed facts, not a uniqueness
  percentage. Leakage is the facts' flags, not a comment. Do not invent another target histogram
  next to TableReport.
- **Do not design the model.** Implications in the data analysis note only.
- **Size limits.** A table too large for the kernel's time or memory blocks the run: explain
  it and ask before profiling a sample of rows or columns, then state the sample in
  the data analysis note. A missing import → load `sk-env` if available to add it after the user agrees; otherwise name the package and stop. The templates need only pandas, `skrub`, `seaborn`, and `matplotlib`. Parquet files need `pyarrow`; a Polars frame is converted with `.to_pandas()`, which needs it too.

## Pre-flight

```
- [ ] Data files: exact paths | none → triage
- [ ] Existing analysis for these files: none | keep | re-run accepted
- [ ] Targets: inferred | `sk ask` | none
- [ ] Families: one file | `sk ask` grouping
- [ ] Load plot-ml-figure if available before figure cells
- [ ] EDA cells (`sk cell add --run`): table reports, figures, printed facts
- [ ] Read the printed facts (`sk cell output <id>`)
- [ ] Add the data analysis note (`sk cell add --markdown`), with the data files
- [ ] Write the project context of the journal (`project.set_context`)
- [ ] `sk ask` five options, including Close (skip if the user already closed the turn)
```

Tick, then run the matching step. Re-emit the checklist with evidence. End of turn only after Close.

## Before the run

After targets and families are resolved, emit 1–3 natural sentences immediately before the run. Say
that this is **local computation in the kernel**: it profiles the confirmed full table family or
families, runs the duplicate / target / bivariate / leakage analyses that apply, and shows a table
report per family and the figures. Name the data scope and the families; do not dump Pre-flight as the
explanation.

Describe cost from facts, not guesses. TableReport and requested plots scale with table size and
number of families; unless a measured duration is already available, say timing depends on those
inputs and do not invent minutes. Emit this preview once, not before every run; refresh it only when
a newly selected extra materially changes the work. If a mandatory question is pending, preview the
possible work but do not run it.

## Procedure (run path)

1. Resolve `TARGETS` and one task per column (`classification` | `regression`) first. An empty list
   is no target. Two or more regression columns are multi-output regression. Resolve families (stop
   condition above). Read `templates/materialize.py`. Before
   its code, set `TARGETS`, `TASKS`, and `FAMILIES` as `(slug, frame)` pairs of pandas DataFrames:
   `pd.read_csv("<file>.csv")` or `pd.read_parquet("<file>.parquet")`, a family's
   shards joined with `pd.concat`. A Polars frame also works; the template converts it. The first family is the one that contains every target when any
   exist. Then append the cell templates that apply, edited to this data — do not paste unused
   branches. One target → `templates/target_regression.py` **or**
   `templates/target_classification.py`, with `TARGET` set. Two or more regression targets →
   `templates/target_multioutput_regression.py` once. No target, several classification columns, or
   a mix → none of those snippets and no `TARGET`. Date or datetime columns on a family →
   `templates/datetime.py` for that family (drop the figure cell unless there is exactly one numeric
   target). Two families that share column names → `templates/drift.py`. Disjoint schemas → no drift
   on the default pass. Do not append join-coverage cells here. A cell must not contain
   `if TARGET`, `if TASK`, `OTHER = None`, empty datetime loops, or “skip this cell”. Load
   `plot-ml-figure` if available **before** writing figure cells, including the first cells.
   Markdown cells are about **this** analysis. Rules: `references/cell_anatomy.md`.
2. Run the first cell, then each template cell in order, with `sk cell add --run --json`
   (`--wait 120` for a large table). The first cell shows a table report per family and prints one
   `EDA facts:` line of JSON: `tables`, `targets` with leakage flags, `complete_target_rows`, and
   `target_target_corr`; the other cells show the figures. If a result is `running`, poll
   `sk cell output <id> --wait 60`; never add the cell again. Read the facts from the cell
   output. On an error, report it, fix the cell (`sk cell edit <id> <code>`), and run it again; do not
   claim outputs from a failed run.
3. Write the data analysis note from `templates/data_analysis.md` and add it with
   `sk cell add --markdown`.
   Inputs: each data file's path and family, the targets, and any sample.
   Glance: one table report per family and nothing else. Modelling implications: include
   feature-engineering _candidates_. Open questions. Reference every report and figure by cell id,
   beside the implication it supports.
   Glance stays TableReport-only. Every figure gets a sentence citing numbers from the printed facts
   or a summary table. Do not keep a figure cell that earns no such sentence (`sk cell delete <id>`). Record the facts later
   turns need — shape, duplicates, each target's balance or skew, leakage flags — with their
   numbers; the note is the durable record of them. Ground claims in the printed facts and
   tables. Do not invent columns.
   Then write the project context of the skore journal, so later sessions see the data without this
   one. In one cell, read `j = project.journal()` and call
   `project.set_context(text, version=j["context"]["version"])` with 3–6 plain lines: the data
   files, the shape, each target and its task, and the findings that shape modelling (skew or
   imbalance, leakage flags, a split concern), with their numbers. Keep the lines of the stored
   context that are about other data files. On `JournalConflictError`, read the journal again and
   merge, never guess a version. End the cell with `print(project.summarize().to_markdown())`.
4. **Continuation board** — unless the user already closed the turn (“EDA is done”, “close the
   turn”): `sk ask` one pick. None is recommended or preselected. After the first md, always ask
   (including when triage sent you here). Do not say “extra-analyses” or “standard extra analysis”
   on this board.

   | Label                                     | Subtitle                                                                                                                                           |
   | ----------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------- |
   | Choose additional pre-defined option      | Name only items that apply: interactions / pairplot, PCA, hypothesis tests, subgroup, time-series, text or geo, join keys / coverage (2+ families) |
   | Provide a query to extend the exploration | Describe an analysis to add (table, test, or plot)                                                                                                 |
   | Describe a plot                           | You name a chart and I add it                                                                                                                      |
   | Research what else to measure             | Search the literature for measurements that apply to this kind of table and problem                                                                |
   | Close                                     | End this stage. Do not add another analysis.                                                                                                       |

   Close → End of turn (User-facing close). Do not rewrite the note on Close. The other
   three picks go to **Keep exploring** and do not ask this board again for the same pick. Duplicate
   / target / leakage stay in Modelling implications, not only Open questions.

   A typed answer is the human's own instruction for this stage: follow it as you would the pick it
   is closest to, and when a pick needs an exact label, confirm that label with a follow-up `sk ask`
   instead of guessing.

If the original prompt already named extras (e.g. PCA), include those cells in step 1 and do not
re-ask that extra.

Refresh (an analysis exists and the user asks for more plots or a changed source): edit the cells
and run steps 2–4 again. Do not re-ask the existing-analysis question.

Always load `plot-ml-figure` if available before writing or rewriting figure cells. The template is
not a license to skip the plotting worker. Missing skill → one-line skip and still follow that tree
(seaborn statistical, simple chart, matplotlib last). Display each figure, then close it.

## Keep exploring

Each pick appends cells to the same analysis. The kernel keeps FRAME and TABLES, so a pick runs only
the new cells (rerun `templates/materialize.py` first after a kernel restart), then adds a new
version of the data analysis note and re-asks the five-option board (run path step 4). Do not say “extra-analyses” or
“standard extra analysis” **anywhere this turn** (replies, checklists, or the board). The file
`references/extra_analyses.md` may be named as a path only. Handle the picked label. Do not ask
keep-versus-close, and do not repeat the board for this pick.

1. **Pre-defined option** — the recipe file `references/extra_analyses.md`. Its own `sk ask`
   with `multiSelect`. Answers come as a list per question (`sk answer --answers`). The question's last line is exactly: Select each one you want. Write nothing
   after that line. Load `plot-ml-figure` if available before figure cells.
2. **Query** — wait for the user’s analysis request. Append cells (load `plot-ml-figure` if a
   figure). Then run the new cells.
3. **Describe a plot** — load `plot-ml-figure` if available; append cells.
4. **Research what else to measure** — load `research-ml-practice` if available, in survey mode,
   with the data analysis note as context. Then `sk ask` with `multiSelect` on only the sourced
   `measure` rows not already in the cells. No option starts selected. The question's last line is
   exactly: Select each one you want. Missing skill → one-line skip and re-ask the board.

### Named concern

A user-named methodology concern on an existing analysis (leakage, “research this”) skips the
existing-analysis question and keeps the analysis. Load `research-ml-practice` if available, in
depth mode with that concern; it returns a research note. Without it, in two
sentences, address the named concern (for leakage: provenance and whether the column is available at
scoring time), citing the flags recorded in the data analysis note. Then `sk ask` with `multiSelect`
on only the sourced `measure` rows of the research note (or, without one, the
`references/extra_analyses.md` measurements) that address it and are not already in the cells. No option starts selected. The question's last line is exactly: Select each one you want.
That line ends the message. Do not say to drop a raw column. A missing measurement is an open
question, not a finding.

## Dispatch

Called from `triage-ml-task` (explore-the-data intent, or a leakage question on the raw table) and
user free-text. Exploration is optional evidence for framing and build, never their prerequisite.

Calls: `plot-ml-figure` if available before **any** figure cells (default cells, extras, free-text,
named-concern measurements). Python inspection with `inspect.signature` or `help` for new symbols.

## End of turn

Run this block **only after Close** (or when the user already closed the turn). Keep exploring never
reaches here. Do not rewrite the note in this block.

### User-facing close

The user-facing message is a short story plus file names. It is not Pre-flight, not a dump of
markdown, and not the printed facts.

1. **Narrative first** — 2–6 sentences of findings for this stage, grounded in Modelling
   implications and the printed facts (shape, targets, leakage or duplicates that shape modelling).
   Do not invent columns. Do not paste the note.
2. **Open these** — name the note cell and the table report cells by id in inline code; the user
   reads them in the timeline. No Skore report on this stage.

This skill owns the close. Then load `triage-ml-task` if available; otherwise stop.
