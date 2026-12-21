---
name: evaluate-ml-pipeline
description: >
  Evaluate one sklearn-compatible learner with the locked validation scheme
  through `experiment.run` and persist structured skore reports. The splitter
  and any non-default score are already on the DataOp from
  `build-ml-pipeline`. This skill requires design notes on the experiment,
  writes the `experiment.run` call without `splitter=`, persists the report,
  appends initial results to `experiment.notes`, and records the locator.
  Finished experiments in `history` are immutable: a new evaluation uses a
  new experiment name.

  TRIGGER when code calls `cross_val_score`, `cross_validate`,
  `classification_report`, `.skb.cross_validate`, or a handwritten metric
  print, or the user asks to score, evaluate, or run CV on one learner.
  Narrative reads of a persisted report belong to `audit-ml-pipeline`.

  HOW TO USE: before any evaluation call. Check framing, design notes, and
  `evaluate consent --name <name>`, emit Pre-flight before code, and confirm
  symbols with `python -m skore_skills api get`.
metadata:
  role: helper
  modelTier: medium
---

# Evaluate ML Pipeline

Score one learner and persist the report through `experiment.run(...)`.
The pipeline, the splitter, and any non-default score are already
declared. Do not hand-roll `cross_val_score`, `cross_validate`,
`classification_report`, or metric prints.

A `SkrubLearner` does not implement sklearn's `fit(X, y)`.
`cross_val_score` raises. Call `experiment.run(learner, data={...})`
and omit `splitter=`, unless `translation.splitter` is `prefit`.

## Human-facing prose

Details: `setup-workspace` `references/human_facing_prose.md`.
Experiment markdown and `#` comments describe this evaluation.
Questions and the close use data-science language: not skill ids,
`G-*` names, or the wrapper CLI. `<!-- results-embed: … -->` is a
site marker.

## Procedure

1. `python -m skore_skills status`. If `status.setup.pending` is
   non-empty and `status.skills.setup-ml-project` is true, load
   `setup-ml-project` and stop. Do not start this skill. If
   `status.setup.env` or `status.setup.workspace` is `declined`, stop
   in one line. Then run `python -m skore_skills frame show` without
   `--revise`.
   - If `frame show` returns `missing_project_locator` or anything
     other than `proceed`, load `frame-ml-problem` and stop. (Skore
     storage mode and project locator are chosen in `frame-ml-problem`,
     not here.)
   - If `translation` is null, stop and do not write an evaluation call.
2. History-dependent pipeline (backward shift, lag, rolling window,
   target shift, or a join with side history): if
   `tests/smoke/test_<name>.py` is missing or pytest is red, stop and
   go back to build (§ Back to build). Do not run evaluation.
3. `python -m skore_skills evaluate consent --name <name>`.
   - `ask`, and this turn has not already answered **Evaluate** from
     `build-ml-pipeline`: quote JSON `context` and present **Evaluate**
     (Recommended) / **Modify** / **Stop**. Stop. "Run evaluation" is
     not consent on a first run.
   - The user already answered **Evaluate** this turn: continue.
   - `stop`:
     - `smoke_missing` → back to build (§ Back to build).
     - `missing_design` → design notes are required before `run`;
       return to `model-ml-pipeline` to create/populate notes and
       approve them.
     - `already_evaluated` → an experiment in `history` is immutable;
       create a new experiment with a new name for another evaluation.
     - `abandoned` / `discarded` → explain and stop.
4. When `policy.skore_mode` is `hub`, verify an API key is available
   before running (`SKORE_HUB_API_KEY`, else `skore hub api-key list`,
   else `skore hub api-key generate --host <host> --workspace
   <workspace>`). Do not call `skore.login`.
5. Emit Pre-flight, then 1–3 sentences: this is full-dataset
   evaluation with the locked scheme and `experiment.run`, persisting
   the report under the experiment's id and moving it to `history`.
   When `translation.splitter` is `prefit`, say the model is fitted on
   the training table and scored on the shipped test table. Name
   `<name>`, the fold count when known, `experiments/<name>.py`, and
   `scratch/results/<name>/`. Timing depends on rows, folds, and the
   learner. Do not invent minutes. If consent is still pending,
   preview and stop.
6. Write the call in `experiments/<name>.py` only, using
   `open_project(PROJECT_ROOT)` and `experiment.run(...)` (see § The
   call below). Run `python -m skore_skills style` after the edit. Do
   not execute `experiments/<name>.py`.
7. Copy `templates/materialize.py` to
   `scratch/results/<name>/materialize.py`, set `NAME = "<name>"`, and
   replace the `<CALL>` block with the same `experiment.run(...)`
   arguments and order. Run that file once with the composed-dev Python
   from `env verify`. It is the only `experiment.run` execution.
   - If `experiment.run` raises `JournalConflictError` (e.g., another
     user or agent already started the row), tell the user someone
     else is running it and propose another backlog row.
   - `experiment.run` starts a `backlog` row (or continues a `running`
     row), evaluates, stores the report under `experiment.id`, and
     moves the row to `history` (releasing it back to `backlog` on
     failure if `run` started it).
   - Read `id.txt`, form the locator, and write `locator.txt`.
   - Fetch the updated experiment version via
     `python -m skore_skills experiment show --name <name>` and append
     an initial post-run summary (headline metric / report overview
     from `report.txt`) to `experiment.notes` via
     `python -m skore_skills experiment notes --name <name> --version <V> --append ...`.
     On a `stale_version` conflict, re-read `experiment show`, show
     the updated notes, and ask before overwriting.
   - When `policy.notebooks` is `true`, run
     `python -m skore_skills notebook fill experiments/<name>.py`,
     adding `--html` only when `policy.site` is also `true`. Do not
     `notebook convert` the experiment.
   - When `policy.site` is `true` and `export-ml-site` is installed,
     run `python -m skore_skills site build --if-stale` after the
     locator and notes update and before audit/review or another gate.
     Then § End of turn.

Every Python probe goes to `scratch/<ts>_<short>.py` and runs with
the composed-dev Python from `env verify`. No inline `python -c`. No
`warnings.filterwarnings` unless the user asks. Confirm skore symbols
with `python -m skore_skills api get`.

## The call

`experiment.run(...)` in `experiments/<name>.py` opens the project
with `open_project(PROJECT_ROOT)` and looks up the experiment by
`NAME`. Omit `splitter=` so skore reuses the DataOp `cv` and
`split_kwargs`, unless `translation.splitter` is `prefit`. Passing any
other `splitter=` drops `split_kwargs`. Wiring:
`references/metadata-routing.md`.

```python
from skore_skills.project import find_experiment, open_project

project = open_project(PROJECT_ROOT)
experiment = find_experiment(project, NAME)
assert experiment is not None
report = experiment.run(learner, data={"table": df})
report
```

When `translation.splitter` is `prefit`, fit on the training table
only, then score the test table:

```python
learner = build_learner()
fitted = learner.fit({"table": train_df})
report = experiment.run(
    fitted,
    data={"table": test_df},
    splitter="prefit",
)
```

An estimator whose `fit` is `(X, y)` uses `experiment.run(estimator,
X, y)` (or `fitted_model, X_test, y_test, splitter="prefit"`). `X`/`y`
and `data` stay mutually exclusive. Interop:
`references/skrub_interop.md`.

- No `Stratified*` for class imbalance.
- Non-default metrics must already be attached via
  `.skb.with_scoring(...)` on the prediction DataOp in
  `build-ml-pipeline` (`references/custom-metrics.md`). Do not call
  `report.metrics.add`.
- Checks are computed when reading the report (in `audit-ml-pipeline`
  and in `materialize.py`'s `checks.html` snapshot). Do not wrap a
  second `project.put` around `experiment.run`.
- `experiment.run` rejects rows already in `history`. To re-evaluate
  with changed code or data, create a new experiment with a new name.

Plots that skore does not already draw load `plot-ml-figure` when
that skill is installed.

## After `run`

`experiment.run` returns the report with `report.id == experiment.id`
and persists it under key `experiment.name`. `materialize.py` writes
`report.id` to `scratch/results/<name>/id.txt`. Form one locator from
that id and write `locator.txt` next to it, before `loop locator` and
`loop artifacts`. Do not put these writes in `experiments/<name>.py`.
Run `python -m skore_skills loop locator --name <name>` and paste JSON
`locator` verbatim. Missing locator is
`n/a — backend did not expose a locator`.

- local — `local workspace: [reports/](../reports/) · id: <id>`, plus
  the absolute `reports/` path.
- hub — the exact report URL when emitted, else
  `hub · project: <project> · id: <id>`.

`materialize.py` also writes `report.html`, `report.txt`,
`checks.html`, `metrics.html`, `pipeline.svg`, and `pipeline/`
(`eval=False`). Do not call `full_report`, and do not call
`skb.report` without `eval=False`.

## End of turn

When `model-ml-pipeline` dispatched this turn, pass JSON `locator` up
and return after the live execution, notes append, and checkpoint
preview above. Do not run close-time `loop notebooks`, `loop
artifacts`, audit, record-outcome, another site build, or `git
end-turn`.

Otherwise this skill owns the close. First run
`python -m skore_skills loop artifacts --name <name>`.
`stop` / `evaluate_incomplete` → name the missing file and do not
audit. `audit` → load `audit-ml-pipeline` when installed. `record` →
skip audit.

Then this order:

1. `python -m skore_skills loop notebooks --name <name>`. On
   `convert`, run `python -m skore_skills notebook fill <source>` for
   every `experiments/` or `audit/` entry (`--html` when `html` is
   true). Re-run step 1 until `action` is `skip`.
2. record-outcome, only once step 1 is `skip`, and before site build.
   Pass the locator, optional headline, and G-AUDIT-FINDING into
   `manage-ml-backlog` (record-outcome mode) when installed so it
   records audit findings, `## Results`, and next-iteration
   implications in `experiment.notes`.
3. `site build` only when `policy.site` is true and `export-ml-site`
   is installed: `python -m skore_skills site build --if-stale`.
4. Checkpoint: 2–6 sentences grounded in the headline / Checks /
   Metrics (or `report.txt` when audit was skipped). Paste the
   `file://` line verbatim when site build succeeded. Trailing tokens:
   JSON `locator` first, then G-AUDIT-FINDING.
5. `python -m skore_skills git end-turn --stage evaluate`. If `invoke`,
   load `persist-ml-git` when installed and stop. Otherwise load
   `triage-ml-task` when installed. Do not run `git commit` here.

## Back to build

A missing `cv`, a missing scorer, a wrong predictor class, and a
missing or red smoke test belong to `build-ml-pipeline`.
- **Dispatched** — return to the caller loop.
- **Entered directly** — load `model-ml-pipeline` when installed,
  naming `<name>`. Do not load `build-ml-pipeline` directly from here.

## Stops

- Pending setup (`status.setup.pending` non-empty) → load
  `setup-ml-project`.
- Unset project locator or incomplete framing → load
  `frame-ml-problem`.
- Missing design notes on experiment → return to `model-ml-pipeline`.
- Experiment already in `history` → create a new experiment name; do
  not overwrite or re-run in place.
- Smoke missing or red on a history-dependent pipeline → back to build.
- `import skore` fails → load `add-python-package`. Do not drop back
  to `cross_val_score`.
- Hyperparameter search, serving, and multi-run tracking are out of
  scope.

## Pre-flight — emit before any code

```
Pre-flight (evaluate-ml-pipeline):
- [ ] sklearn, skrub, skore import
- [ ] frame show is proceed; DataOp cv matches translation
      (or holdout / prefit, and the marker has no cv)
- [ ] project locator configured in .skore (local | hub)
- [ ] hub: API key present (env or skore hub api-key list) | n/a (local)
- [ ] experiment exists with design notes and status in {backlog, running}
- [ ] evaluate consent is satisfied (user answered Evaluate)
- [ ] Call site is experiments/<name>.py (not executed)
- [ ] The one run is scratch/results/<name>/materialize.py
- [ ] experiment.run omits splitter= (or splitter="prefit" with test table only)
- [ ] Smoke: passing | n/a (no history-dependent step) | STOP
```

## References

- `references/metadata-routing.md` — the locked `cv` stays on the DataOp.
- `references/skrub_interop.md` — env-dict versus `(X, y)`.
- `references/g_skore_mode.md` — Project locator and `open_project`.
- `references/reports.md` — when `evaluate` is too coarse.
- `references/custom-metrics.md` — non-default metrics via `.skb.with_scoring`.
- `references/custom-checks.md` — custom checks on loaded reports.
