---
name: evaluate-ml-pipeline
description: >
  Evaluate one sklearn-compatible learner with the locked validation scheme
  through `experiment.run` and persist structured skore reports. The splitter
  and any non-default score are already on the DataOp from
  `build-ml-pipeline`. Require design notes, call `experiment.run` without
  `splitter=`, and record the locator. Results go into `experiment.notes`
  once, in record-outcome (`manage-ml-backlog`).
  For shipped train/test tables, fit on train then pass `splitter="prefit"`
  with test only. A finished `history` report is not re-runnable in place;
  use a new name (notes stay editable). Dispatched turns return the locator;
  standalone owns evaluate close.

  TRIGGER when code calls `cross_val_score`, `cross_validate`,
  `classification_report`, `.skb.cross_validate`, or a handwritten metric
  print, or the user asks to score or run CV on one learner.

  HOW TO USE: check framing, locator, notes, and `evaluate consent --name`,
  emit Pre-flight, and confirm symbols with `python -m skore_skills api get`.
metadata:
  role: helper
  modelTier: medium
---

# Evaluate ML Pipeline

Score one learner and persist the report through `experiment.run`.
The pipeline, the splitter, and any non-default score are already
declared. Do not hand-roll `cross_val_score`, `cross_validate`,
`classification_report`, or metric prints.

A `SkrubLearner` does not implement sklearn's `fit(X, y)`.
`cross_val_score` raises. Call `experiment.run(learner, data={...})`
and omit `splitter=`, unless `translation.splitter` is `prefit`.

## Human-facing prose

Details: `setup-workspace` `references/human_facing_prose.md`.
Experiment markdown and `#` comments describe this evaluation.
Questions and the close use the same data-science language: not
skill ids, `G-*` names, or the wrapper CLI.
`<!-- results-embed: … -->` is a site marker.

## Procedure

1. `python -m skore_skills status`. If `status.setup.pending`
   is non-empty and `status.skills.setup-ml-project` is true,
   load `setup-ml-project` and stop. Do not start this skill.
   When it returns, continue. Do not load it again on this turn.
   If that skill is not installed, name the pending pieces in
   one line and stop. Do not invent `git init`, scaffold, or
   `env init`. If `status.setup.env` or `status.setup.workspace`
   is `declined`, stop in one line. A declined `git` or
   `editable` is not asked again; continue. Then
   `python -m skore_skills frame show` without
   `--revise`. If `frame show` returns `missing_project_locator`
   or anything other than `proceed` (including incomplete framing),
   load `frame-ml-problem` and stop. Do not ask for consent or
   storage mode here (the skore mode and project locator are
   configured in `frame-ml-problem`), and do not show an
   `experiment.run` / `skore.evaluate` call, even as a preview.
   `translation` null → stop. Do not write an evaluation call.
2. History-dependent pipeline (backward shift, lag, rolling
   window, target shift, or a join with side history): if
   `tests/smoke/test_<name>.py` is missing or pytest is red,
   stop and go back to build (§ Back to build). Do not write
   `experiment.run`. Documented n/a only when there is no
   history-dependent step.
3. `python -m skore_skills evaluate consent --name <name>`.
   - `ask`, and this turn has not already answered **Evaluate**
     from `build-ml-pipeline`: quote JSON `context` and present
     Evaluate (Recommended) / Modify / Stop. Stop. "Run
     evaluation" is not consent on a first run.
   - `context.status` is `running` and this session did not start
     the row, and the user has not said it is theirs: ask whose run
     it is before going on. `running` is another user's or agent's
     claim unless the user says otherwise; leave it untouched then.
   - The user already answered **Evaluate** this turn: continue.
   - `stop`:
     - `smoke_missing` → back to build (§ Back to build).
     - `missing_design` → design notes are required before `run`;
       return to `model-ml-pipeline` to populate and approve them.
     - `already_evaluated` → an experiment in `history` cannot be
       re-run in place; create a new experiment with a new name for
       another evaluation (its notes stay editable for record-outcome).
     - `aside` / `abandoned` / `discarded` → explain and stop
       (an `aside` idea must be promoted to `backlog` before
       running).
4. Project mode & Hub auth. Read `status.policy.skore_mode` and
   `status.policy.project`. Storage mode is chosen in
   `frame-ml-problem`, not here; a switch or migration loads
   `sync-ml-reports` when that skill is installed. Constructors
   and locator rules: `references/g_skore_mode.md`. Hub does not
   call `skore.login`. Before the materialize run, when mode is
   hub: a set `SKORE_HUB_API_KEY`, a successful Hub `put` already
   in hand, or a `skore hub api-key list` row for this host and
   workspace means the key is present — do not generate and do
   not ask for the host again. Otherwise run
   `skore hub api-key generate --host <host> --workspace <workspace>`
   and wait for the browser device login. Do not pass `--force`
   unless the user asked to replace the key. Do not read
   `~/.skore.hub/credentials.json` or `.skore` for secrets.
5. Emit Pre-flight, then 1–3 sentences: this is local
   full-dataset evaluation with the locked scheme through
   `experiment.run`, persisting the report under the experiment's
   id and moving the row to `history`. When `translation.splitter`
   is `prefit`, say the model is fitted on the training table and
   scored on the shipped test table. Name `<name>`, the fold count
   when known, and `experiments/<name>.py` plus
   `scratch/results/<name>/`. Timing depends on rows, folds, and
   the learner. Do not invent minutes. If consent is still
   pending, preview and stop.
6. Write the call in `experiments/<name>.py` only, opening the
   project with `open_project(PROJECT_ROOT)` and calling
   `experiment.run(...)` (see § The call below). Run
   `python -m skore_skills style` after the edit. The experiment
   ends at `experiment.run(...)` and a bare `report`. Do not
   execute this file.
7. Copy `templates/materialize.py` to
   `scratch/results/<name>/materialize.py`. Set `NAME = "<name>"`
   and replace the `<CALL>` block with the experiment's
   `experiment.run(...)` call, same arguments and order. Run that
   file with the composed-dev Python from `env verify`. It is
   the only `experiment.run` execution. Keep the block inside its
   `else:`: once the row is `history`, running the file again reloads
   the stored report and only rewrites the artifacts.
   - If the file fails after `experiment.run` returned (row already
     `history`), fix the cause and run it again. Do not create a new
     experiment for that.
   - Before the first run of a skrub learner, the env needs
     `skrub>=0.12` (checks need it): upgrade through
     `add-python-package`. Do not upgrade across 0.12 after the run;
     a report stored with an older skrub cannot be loaded then. The
     script writes `Checks unavailable` in that case; say so.
   - `experiment.run` does not reject a row that was already
     `running`, so it cannot detect another user's claim; the check
     in step 3 does. On `JournalConflictError` (the row changed while
     this turn held it), re-read `experiment show --name <name>`,
     tell the user what changed, and do not retry blindly.
   - `experiment.run` starts a `backlog` row (or continues a
     `running` row), evaluates, stores the report under
     `experiment.id`, and moves the row to `history` (releasing it
     back to `backlog` on failure if `run` started it).
   - If `experiment.run` fails on a row that was already `running`
     (claimed earlier by `manage-ml-backlog`), `run` leaves it
     `running`. Fix the cause and re-run, or, when the user stops,
     release it with
     `python -m skore_skills experiment release --name <name> --version <V>`
     (or `experiment abandon --name <name> --reason "<reason>" --version <V>`),
     reading `<V>` from `experiment show --name <name>`.
   - Read `id.txt`, form the locator, and write `locator.txt`.
   - Do not write results into `experiment.notes` here.
     Record-outcome (`manage-ml-backlog`) is the only writer of the
     post-run `## Status` and `## Results`.
   - When `policy.notebooks` is `true`, run
     `python -m skore_skills notebook fill experiments/<name>.py`,
     adding `--html` only when `policy.site` is also `true`. Do
     not `notebook convert` the experiment, and do not run the
     experiment file. When notebooks is `null` or `false`, do not
     change policy and do not fill.
   - When `policy.site` is `true` and `export-ml-site` is
     installed, run `python -m skore_skills site build --if-stale`
     after the locator and before audit/review or
     another user gate. This exposes the result viewers
     immediately. It does not replace the close-time build after
     record-outcome. Then End of turn. Do not add materialize
     writes to the experiment file.

Every Python probe goes to `scratch/<ts>_<short>.py` and runs
with the composed-dev Python from `env verify`. No inline
`python -c`. No `warnings.filterwarnings` unless the user asks.
An unconfirmed signature stays unwritten. End that probe with
`BLOCKED: <class> signature needs an API lookup that cannot run
this turn (<why>).` A cache hit is a satisfied lookup.

## The call

`experiment.run` in `experiments/<name>.py` (opening the project
with `open_project(PROJECT_ROOT)` and finding the experiment with
`find_experiment(project, NAME)`). Omit `splitter=` so skore reuses
the DataOp `cv` and `split_kwargs`, unless `translation.splitter` is
`prefit`. Passing any other `splitter=` drops `split_kwargs`.
Omitted `splitter=` with no DataOp `cv` is an 80/20 holdout, correct
only when `translation.report` is `EstimatorReport` and
`translation.splitter` is null. Wiring:
`references/metadata-routing.md`.

```python
from skore_skills.project import find_experiment, open_project

project = open_project(PROJECT_ROOT)
experiment = find_experiment(project, NAME)
assert experiment is not None
report = experiment.run(learner, data={"table": df})
report
```

When `translation.splitter` is `prefit`, fit on the training
table only, then score the test table. Confirm `fit` and
`evaluate` with `api get`. Do not pass the training table into
`experiment.run`. Omitting `splitter=` here draws a new 80/20 split
of the test table. Do not concatenate the two tables.

```python
learner = build_learner()
fitted = learner.fit({"table": train_df})
report = experiment.run(
    fitted,
    data={"table": test_df},
    splitter="prefit",
)
```

An estimator whose `fit` is `(X, y)` uses the same rule:

```python
fitted_model = LogisticRegression().fit(X_train, y_train)
report = experiment.run(
    fitted_model, X_test, y_test, splitter="prefit"
)
```

`X` / `y` and `data` stay mutually exclusive.

- `SkrubLearner` — `experiment.run(learner, data={...})`. Keys
  are the `skrub.var` names. Interop:
  `references/skrub_interop.md`.
- An estimator whose `fit` is `(X, y)` —
  `experiment.run(estimator, X, y)`. Still omit `splitter=`
  when the locked `cv` is already the evaluation scheme. The
  prefit call above is the exception: the estimator is already
  fitted, and `X` and `y` are the test table.

The `cv` on `mark_as_X` is `KFold`, `GroupKFold`, or the
date-based class from build. If `translation` names a `cv` and
the marker has none, go back to build (§ Back to build). Do
not wire `split_kwargs` here. Empty `split_kwargs` plus a
possible group column → back to build. Do not default to
`KFold`. `translation.splitter` `prefit` is not a `cv` on
the marker.

No `Stratified*` for class imbalance. It compresses across-fold
variance.

The headline is `translation.metric`. A name on the skore
default list in `build-ml-pipeline` needs no scorer, except
`multioutput-regression`: the default regression metrics are
per output, and the locked aggregate must already be
`.skb.with_scoring(...)`. Any other name must already be
`.skb.with_scoring(...)` on the prediction DataOp. If it is
not, go back to build (§ Back to build) before `skore.evaluate`.
Do not call `report.metrics.add`. When the scorer is attached,
that name is a row in `report.metrics.summarize().frame()`.
For `multioutput-regression`, that frame also has one row per
output. Do not average those rows away in the experiment file.
The close may quote the locked aggregate; the per-output rows
stay in the stored report. `skore.evaluate` has no
`scoring=` argument (`references/custom-metrics.md`). If the
name is attached and still missing from that frame, the
predictor class is wrong: it must be the mixin, then
`BaseEstimator` (`RegressorMixin` or `ClassifierMixin` first).
Go back to build (§ Back to build). `BaseEstimator` alone, and
`BaseEstimator` before the mixin, both fail.

An extra check the user asks for after the lock:
`references/custom-checks.md`. Subclass `skore.Check` at module
level in `src/<pkg>/checks.py` and apply `report.checks.add(...)`
before `report.checks.summarize()`, on the returned report and again
after every reload: the stored report does not keep it. `add`
extends SKD checks. Do not invent a check.
Confirm `Check` and `checks.add` with `api get`.

`experiment.run(...)` evaluates and persists the report under
`experiment.name` with `report.id == experiment.id` and moves the
experiment to `history`. Do not call a second `project.put`.
`materialize.py` runs `report.checks.summarize()` (no `fast_mode`,
no `ignore`) on the returned report to write `checks.html`.
Finished `history` rows cannot be re-run in place: create a new
experiment with a new name for a fresh run.

Escalate past `evaluate` only when the dispatcher is too coarse
(`references/reports.md`): `EstimatorReport` for one held-out
fit, `CrossValidationReport` for per-fold artifacts. Holdout uses
`EstimatorReport`.

CV is necessary but not sufficient for any pipeline with
history-dependent features. `experiment.run` materializes the
graph once with one env-dict and splits indices. The smoke test
exercises a fresh env-dict at predict time. A passing smoke
test is still required before recording the outcome.

The human experiment file contains `experiment.run(...)` and is
not executed. The same call is copied into
`scratch/results/<name>/materialize.py`, which is the only run,
so `experiment.run` happens once. An audit file, a scratch probe,
or `notebook convert` on the experiment must not call it. Read a
stored report with `project.summarize()` then `project.get(id)`.
`get(key)` raises `KeyError` or `ValueError` because `get` is by
id. Do not re-run `experiment.run` to paper over that.

Plots that skore does not already draw load `plot-ml-figure`
when that skill is installed.

## After `run`

`experiment.run` returns the stored report and persists it under
key `experiment.name`. `materialize.py` writes the newest backend
id for that key from `project.summarize().frame()` (`index` level
`"id"`) to `scratch/results/<name>/id.txt`. Form one locator from
that id and write `locator.txt` next to it, before `loop locator`
and `loop artifacts`. Do not put these writes in
`experiments/<name>.py`. Run
`python -m skore_skills loop locator --name <name>` and paste
JSON `locator` verbatim. Missing locator is
`n/a — backend did not expose a locator`.

- local — `local workspace: [reports/](../reports/) · id: <id>`,
  plus the absolute `reports/` path. Do not link a private file.
- hub — the exact `Consult your report at …` URL:
  `[Open report](<url>) · hub · id: <id>`. If Skore emits no
  URL, link the project landing page as `Open project`.
- mlflow is not a journal mode: `open_project` rejects it, so this
  skill does not evaluate into MLflow. For an existing MLflow report
  locator use the sync-ml-reports wording; do not invent a browser link.

The script writes `report._repr_html_()` to
`scratch/results/<name>/report.html`, `repr(report)` to
`report.txt`, `checks.html`, and `metrics.html`. It regenerates
the Method viewer from the in-memory learner:
`report.estimator_` on `EstimatorReport`,
`report.reports_[0].estimator_` on `CrossValidationReport`.
A `SkrubLearner` wraps its DataOp in `learner.data_op`. From
`learner.data_op.skb` the script writes `pipeline.svg` with
`draw_graph().svg` and the DataOp report to
`scratch/results/<name>/pipeline/` with `report(eval=False,
open=False, overwrite=True, output_dir=...)`. No `environment`.
That does not fit. Do not call `full_report`, and do not call
`report` without `eval=False`. If Graphviz still fails after one
`add-python-package` retry for `skrub`, name the error in one line.

## End of turn

When `model-ml-pipeline` dispatched this turn, pass JSON
`locator` up and return after the live execution
and checkpoint preview above. Do not run the close-time
`loop notebooks`, `loop artifacts`, audit, record-outcome,
another site build, or `git end-turn`.

Otherwise this skill owns the close. First run
`python -m skore_skills loop artifacts --name <name>`.
`stop` / `evaluate_incomplete` → name the missing file and do
not audit. `audit` → load `audit-ml-pipeline` when installed.
`record` → skip audit. `record` is that command's action, not
the notebook gate. Do not convert in the audit skill.

Then this order. Do not reorder it. `loop notebooks` continues
only on `skip`.

1. `python -m skore_skills loop notebooks --name <name>`. Treat
   JSON `action` as authoritative. Do not record-outcome,
   `site build`, or `git end-turn` while `action` is `convert`.
   `not_evaluated` does not convert.
2. On `convert`, run
   `python -m skore_skills notebook fill <source>` for every
   `experiments/` or `audit/` entry, with `--html` when `html`
   is true. Do not `notebook convert` those files. Fill does not
   `put`. `materialize.py` does not evaluate a `history` row again:
   re-run it only to rewrite missing artifacts. A call that changed
   since the evaluation needs a new experiment.
   Filling only `audit/<name>.py` is not the close. The
   unfitted-snapshot ban does not apply: fill the experiment
   script even though it contains `experiment.run`. Re-run step
   1 until `action` is `skip`. Missing jupytext / nbformat /
   nbconvert → one line naming `add-python-package`.
3. record-outcome, only once step 1 is `skip`, and before site
   build. If audit ran, pass its digest and G-AUDIT-FINDING into
   `manage-ml-backlog` when that skill is installed, with the
   locator from step 2 when the experiment script was converted.
   If audit did not run, call record-outcome with that locator,
   the user's headline, if any, and `n/a — audit not run`.
   Missing backlog skill → one line. Do not finalize `## Results`
   here. Never mark complete while smoke is red.
4. `site build` only when `policy.site` is true and
   `export-ml-site` is installed:
   `python -m skore_skills site build --if-stale`. It embeds
   `audit/<name>.nb.html` under `## Notebooks`; do not add
   `<!-- results-embed: audit -->`. If `site build` errors with
   `mkdocs-material is required`, load `add-python-package` for
   `mkdocs-material` (agent) and build once more. Do not
   `pixi add` / `uv add`. Name a build error; do not fail the
   turn.
5. Checkpoint, below. When `policy.site` is true and the
   checkpoint build succeeded, say the website has been updated
   and paste the `file://` line from that output verbatim. Do
   not name `html/experiments/<name>.html`. When the site was not
   built, do not claim it was updated.
6. `python -m skore_skills git end-turn --stage evaluate`. If
   JSON `action` is `invoke`, load `persist-ml-git` when
   installed and stop. Otherwise load `triage-ml-task` when
   installed. Do not run `git commit` here.

### Checkpoint

Standalone only. 2–6 sentences of the result, grounded in the
headline or, when audit was skipped, `report.txt`. If audit
ran, ground the story in its Checks and Metrics. Do not invent
a metric.

Links: when `policy.site` is true and the build succeeded, say
the website has been updated and paste the `file://` line from
that output verbatim.
Do not name `html/experiments/<name>.html`. When the site was not
built, do not claim it was updated.

Tokens after the narrative: JSON `locator` first, then
G-AUDIT-FINDING (`n/a — audit not run` when skipped).

## Back to build

A missing `cv`, a missing scorer, a wrong predictor class, and a
missing or red smoke test are pipeline fixes that belong to
`build-ml-pipeline`. How to get there depends on who loaded this
skill:

- **Dispatched** — `model-ml-pipeline` or `build-ml-pipeline`
  loaded this skill this turn: stop and return to that loop, which
  goes back to build for the fix.
- **Entered directly** — the user asked to evaluate, or the entry
  skill routed here: load `model-ml-pipeline` when
  `status.skills.model-ml-pipeline` is true, and name `<name>`. It
  resumes the approved design and re-enters build for the fix, on
  the model tier that build declares. Do not load
  `build-ml-pipeline` from here: a sub-step this skill loads runs
  on at most this skill's own tier. Missing `model-ml-pipeline` →
  say in one line that the pipeline needs a fix in build, and stop.

Either way, write no `experiment.run` this turn.

## Stops

- Pending setup (`status.setup.pending` non-empty) → load
  `setup-ml-project`. A declined `git` is not asked again. A
  declined env or workspace stops.
- Unset project locator or incomplete framing → load
  `frame-ml-problem`.
- Missing design notes on experiment → return to
  `model-ml-pipeline`.
- Experiment already in `history` → create a new experiment name;
  do not overwrite or re-run in place.
- Smoke missing or red on a history-dependent pipeline → back to
  build (§ Back to build).
- Empty `split_kwargs` plus a possible group column → back to
  build (§ Back to build). Do not default to `KFold`.
- `import skore` fails → load `add-python-package`. Do not drop
  back to `cross_val_score`.
- Hyperparameter search, serving, and multi-run tracking are
  out of scope.
- A missing package loads `add-python-package` when installed.
  Do not run `env add` here.

## Pre-flight — emit before any code

```
Pre-flight (evaluate-ml-pipeline):
- [ ] sklearn, skrub, skore import
- [ ] frame show is proceed; DataOp cv matches translation
      (or holdout / prefit, and the marker has no cv)
- [ ] project locator is set in .skore (local | hub)
- [ ] hub: API key present (env, list, or put already succeeded)
      | n/a (local)
- [ ] experiment exists with design notes and status in {backlog, running}
- [ ] evaluate consent is satisfied (user answered Evaluate)
- [ ] Call site is experiments/<name>.py (not executed)
- [ ] The one run is scratch/results/<name>/materialize.py
      (not cells in the experiment file)
- [ ] experiment.run omits splitter=
      (or splitter="prefit" and only the test table is passed)
- [ ] Smoke: passing | n/a (no history-dependent step) | STOP
```

## References

- `references/metadata-routing.md` — the locked `cv` stays on
  the DataOp; evaluate omits `splitter=`.
- `references/skrub_interop.md` — env-dict versus `(X, y)`.
- `references/g_skore_mode.md` — Project locator and `open_project`.
- `references/reports.md` — when `evaluate` is too coarse.
- `references/custom-metrics.md` — a non-default metric via
  `with_scoring`.
- `references/custom-checks.md` — a check the user asked for.
- `templates/materialize.py` — the only evaluation run. Copy
  to `scratch/results/<name>/materialize.py`.
