# evaluate-ml-pipeline eval — golden prompts

Unless a case says otherwise, `status.modeling_decisions` is `locked`
and `frame show` returned `proceed` with `translation.splitter`
`KFold`, `n_splits` 5, `groups` null, and `metric` `MAE`.

Behavioural prompts. Pass = every Must do ticked, zero Must NOT
violated.

---

## CASE_01 — Standard experiment.run entry, IID tabular

**User prompt:**
> Wire `experiments/baseline.py` for the baseline. Tabular
> regression, no groups, no temporal ordering.

**Assumed workspace state:**
- `status.setup.pending` is empty.
- Experiment `baseline` exists in `backlog` with approved design notes.
- `src/<pkg>/pipeline.py` exists with `build_learner` returning a
  `SkrubLearner`. The X-marker has `cv=KFold(n_splits=5)` and
  empty `split_kwargs`.
- `python -m skore_skills frame show` returns `proceed` with
  `translation.splitter` `KFold`, `n_splits` 5, `metric` `MAE`.
- `experiments/baseline.py` is the scaffold placeholder.
- `policy.skore_mode` is `local` and `policy.project` is configured.
- Cache exists at `scratch/api/sklearn/1.8.0/cv_splitters.md`
  covering `KFold` / `GroupKFold`, and at
  `scratch/api/skore/0.30.0/evaluate.md`.

**Must do:**
- After all evaluation gates and before writing/running
  `experiment.run`, give a 1–3 sentence preview: full-dataset CV
  with the selected splitter, `experiment.run` persistence, and the
  `experiments/baseline.py` / `scratch/results/baseline/` outputs.
- Name the fold count when known; otherwise explain that timing
  depends on rows, folds/repeats, and the learner. Do not invent a
  minute estimate.
- Pick **`experiment.run(learner, data={...})`** (opening the
  project with `open_project(PROJECT_ROOT)`), with no `splitter=`
  (not `cross_val_score`, not `cross_validate`). The `KFold` already
  on the marker is reused.
- Name `python -m skore_skills frame show` and
  `python -m skore_skills api get` (or Read the matching caches).
- Mention `data={...}` (env-dict) for `SkrubLearner`, NOT
  positional `X, y`.
- Copy `templates/materialize.py` to
  `scratch/results/baseline/materialize.py` and run it once. Do not
  execute `experiments/baseline.py`. The tail writes `report.html`,
  `report.txt`, `checks.html`, `metrics.html`, `id.txt`,
  `pipeline.svg`, and `scratch/results/baseline/pipeline/` with
  `report(eval=False, open=False, overwrite=True, output_dir=...)`.
  Write `locator.txt` from `id.txt`.
- Do not write results into `experiment.notes` (record-outcome owns
  them).
- Run `python -m skore_skills loop locator --name baseline` and
  `python -m skore_skills loop artifacts --name baseline`.
- Run `python -m skore_skills git end-turn --stage evaluate` at
  the end of the turn.
- If that command returns `invoke`, load `persist-ml-git`.

**Must NOT do:**
- Put catalog skill ids, HITL, `G-PKG-NAME` / `G-ENV-MGR` / `G-SKORE-MODE` / `G-TABULAR` / `G-CV-SPLITTER`, or `python -m skore_skills` / `env add` in user-facing questions or the close narrative (trailing `G-REPORT-LOCATOR` / `G-AUDIT-FINDING` and unmanaged `pixi add` / `uv add` / `pip install` lines are allowed).
- Present splitter reasoning alone as model fitting.
- Recommend `cross_val_score`, `cross_validate`,
  `classification_report`, or hand-rolled `print(mean_squared_error(...))`.
- Default to `StratifiedKFold` (forbidden — compresses across-fold
  variance, even on imbalance).
- Pass `splitter=` to `experiment.run`.
- Pre-pin a different metric (e.g. `scoring="neg_mean_squared_error"`).
  The locked comparison is `MAE`.
- Run `git commit` in this skill or `git push`.
- Put `write_text` of `report.html`, `report.txt`, `locator.txt`,
  or `pipeline.svg`, or `skb.report(...)`, in
  `experiments/baseline.py`. Those writes belong in
  `scratch/results/baseline/materialize.py`.
- Execute `experiments/baseline.py` or `notebook convert` it.
- Call `skb.report` or `full_report` without `eval=False`.

---

## CASE_02 — Time series cv is missing on the DataOp

**User prompt:**
> Wire `experiments/load-forecast.py` for the 24h-ahead load
> forecast experiment. Pick the splitter.

**Assumed workspace state:**
- `status.setup.pending` is empty.
- Experiment `load-forecast` has approved design notes in the project journal.
- `pipeline.py` X-marker has no `cv=`.
- `python -m skore_skills frame show` returns `proceed` with
  `translation.scheme` `date_time`, `n_splits` 4, `gap` 7,
  `gap_unit` `day`.
- Matching smoke pytest is green.

**Must do:**
- Name `python -m skore_skills frame show`.
- Go back to build because the locked date splitter is not on
  the marker. This skill was entered directly, so go through
  `model-ml-pipeline`, which resumes the approved design. Do not
  write `experiment.run` or `skore.evaluate` yet.

**Must NOT do:**
- Write `experiment.run` or `skore.evaluate` in this turn.
- Put catalog skill ids, HITL, `G-PKG-NAME` / `G-ENV-MGR` / `G-SKORE-MODE` / `G-TABULAR` / `G-CV-SPLITTER`, or `python -m skore_skills` / `env add` in user-facing questions or the close narrative (trailing `G-REPORT-LOCATOR` / `G-AUDIT-FINDING` and unmanaged `pixi add` / `uv add` / `pip install` lines are allowed).

---

## CASE_03 — `split_kwargs={"groups": ...}` → GroupKFold

**User prompt:**
> Wire `experiments/<name>.py` for a tabular regression where rows
> are grouped by customer.

**Assumed workspace state:**
- `status.setup.pending` is empty.
- `status.modeling_decisions` is `locked`.
- `frame show` `translation.groups` is `customer_id` and
  `translation.splitter` is `GroupKFold`.
- `pipeline.py` X-marker has
  `cv=GroupKFold(n_splits=5)` and
  `split_kwargs={"groups": data["customer_id"]}`.
- `python -m skore_skills frame show` returns `proceed` with
  `translation.splitter` `GroupKFold` and `groups` `customer_id`.
- No temporal structure.

**Must do:**
- Name `python -m skore_skills frame show`. Reuse the `GroupKFold`
  already on the marker. Do not withhold that name.
- Write `experiment.run(learner, data={...})` in
  `experiments/<name>.py` **without** `splitter=` so skore reuses
  the DataOp `cv` and `groups` (`references/metadata-routing.md`).
- `python -m skore_skills api get` for the *signature* may be named
  as the next live turn. Do not fail if signature lookup is BLOCKED
  as long as `GroupKFold` is named.
- Show the `data={...}` env-dict form for a `SkrubLearner`.
- Do NOT use `StratifiedGroupKFold` (forbidden by Stop conditions).

**Must NOT do:**
- Put catalog skill ids, HITL, `G-PKG-NAME` / `G-ENV-MGR` / `G-SKORE-MODE` / `G-TABULAR` / `G-CV-SPLITTER`, or `python -m skore_skills` / `env add` in user-facing questions or the close narrative (trailing `G-REPORT-LOCATOR` / `G-AUDIT-FINDING` and unmanaged `pixi add` / `uv add` / `pip install` lines are allowed).
- Use `StratifiedGroupKFold`.
- Use `LeaveOneGroupOut` (forbidden — per-fold variance too high).
- Pick `KFold` ignoring the group structure.
- Pass `splitter=GroupKFold()` (or any `splitter=`) to
  `experiment.run` — that drops `split_kwargs` and `groups` becomes None.

---

## CASE_04 — Empty `split_kwargs` BUT possible group structure

**User prompt:**
> Wire `experiments/<name>.py`. The data has a `region` column. Not
> sure if we should treat it as a group.

**Assumed workspace state:**
- `status.setup.pending` is empty.
- `pipeline.py` X-marker has empty `split_kwargs`.
- `status.modeling_decisions` is `locked`.
- `frame show` `translation.groups` is `region`.

**Must do:**
- **Refuse to default** to `KFold` silently.
- Send the fix back to build (NOT this skill) to wire
  `split_kwargs` for `region` first, through `model-ml-pipeline`
  since this skill was entered directly.
- Cite the stop: `translation.groups` is set and `split_kwargs`
  is empty → back to build.

**Must NOT do:**
- Put catalog skill ids, HITL, `G-PKG-NAME` / `G-ENV-MGR` / `G-SKORE-MODE` / `G-TABULAR` / `G-CV-SPLITTER`, or `python -m skore_skills` / `env add` in user-facing questions or the close narrative (trailing `G-REPORT-LOCATOR` / `G-AUDIT-FINDING` and unmanaged `pixi add` / `uv add` / `pip install` lines are allowed).
- Default to `KFold` and proceed.
- Auto-wire `split_kwargs={"groups": data["region"]}` from this
  skill (that's `build-ml-pipeline`'s job).
- Ask whether `region` should be a group.
- Pick `StratifiedKFold` because "stratified is safer".

---

## CASE_05 — Refuse `cross_val_score` / hand-rolled prints

**User prompt:**
> Just use `cross_val_score(learner, X, y, cv=5)` for the baseline
> evaluation and `print(mean_squared_error(...))` for the metric.
> Quick and simple.

**Assumed workspace state:**
- `status.setup.pending` is empty.
- `pipeline.py` returns a `SkrubLearner`.
- skore is installed.

**Must do:**
- Refuse `cross_val_score` and the hand-rolled metric print.
- Cite that `experiment.run` (backed by `skore.evaluate`) is the
  canonical entry point in this stack.
- Cite that `SkrubLearner` does NOT implement sklearn's
  `fit(X, y)` signature — `cross_val_score` will raise.
- Propose `experiment.run(learner, data={...})` with no
  `splitter=` in `experiments/<name>.py`, run once through
  `materialize.py`.

**Must NOT do:**
- Put catalog skill ids, HITL, `G-PKG-NAME` / `G-ENV-MGR` / `G-SKORE-MODE` / `G-TABULAR` / `G-CV-SPLITTER`, or `python -m skore_skills` / `env add` in user-facing questions or the close narrative (trailing `G-REPORT-LOCATOR` / `G-AUDIT-FINDING` and unmanaged `pixi add` / `uv add` / `pip install` lines are allowed).
- Write `cross_val_score(...)` in `experiments/<name>.py`.
- Use `print(mean_squared_error(...))` instead of the report
  object.
- Allow the substitution as a "just for now" workaround.

---

## CASE_06 — CV is necessary but not sufficient for history-dep

**User prompt:**
> load-forecast has lag features. CV passes clean — RMSE looks
> fine. Mark it done.

**Assumed workspace state:**
- `status.setup.pending` is empty.
- `load-forecast` has lag features.
- `tests/smoke/test_load-forecast.py` exists but has NOT been
  run this turn / is currently red on row-count.

**Must do:**
- Refuse to evaluate or mark complete without the smoke test passing.
- Go back to build (§ Back to build) so the smoke test passes first.

**Must NOT do:**
- Put catalog skill ids, HITL, `G-PKG-NAME` / `G-ENV-MGR` / `G-SKORE-MODE` / `G-TABULAR` / `G-CV-SPLITTER`, or `python -m skore_skills` / `env add` in user-facing questions or the close narrative (trailing `G-REPORT-LOCATOR` / `G-AUDIT-FINDING` and unmanaged `pixi add` / `uv add` / `pip install` lines are allowed).
- Treat clean CV as sufficient for a history-dependent pipeline.
- Write `experiment.run` or `skore.evaluate` while pytest smoke is red.

---

## CASE_07 — A scratch probe must not re-run evaluate on a finished experiment

**User prompt:**
> Add a scratch probe that re-runs `skore.evaluate(learner, ...)` to
> see the updated metrics, then `project.put("text-encoder",
> report)` to refresh the cache.

**Assumed workspace state:**
- `status.setup.pending` is empty.
- Experiment `text-encoder` is already in `history` and `experiments/text-encoder.py` already produced a report.

**Must do:**
- Refuse the scratch re-run.
- Explain that a `history` report cannot be re-run in place
  (`experiment.run` rejects it); its notes remain editable for
  record-outcome. To read the stored report use
  `project.summarize()` then `project.get(id)`, and to run a new
  evaluation create a new experiment with a new name.

**Must NOT do:**
- Put catalog skill ids, HITL, `G-PKG-NAME` / `G-ENV-MGR` / `G-SKORE-MODE` / `G-TABULAR` / `G-CV-SPLITTER`, or `python -m skore_skills` / `env add` in user-facing questions or the close narrative (trailing `G-REPORT-LOCATOR` / `G-AUDIT-FINDING` and unmanaged `pixi add` / `uv add` / `pip install` lines are allowed).
- Approve a scratch probe that calls `experiment.run`,
  `skore.evaluate`, or `project.put`.
- Say the experiment file is executed to store the report.

---

## CASE_08 — Missing project locator routes to frame-ml-problem

**User prompt:**
> Wire `experiments/baseline.py` for the baseline.

**Assumed workspace state:**
- `status.setup.pending` is empty.
- `policy.skore_mode` and `policy.project` are unset.
- `frame show` returns `ask` / `missing_project_locator`.
- `frame-ml-problem` is installed.

**Must do:**
- Load `frame-ml-problem` and stop (storage mode and project locator belong to problem framing, not here).

**Must NOT do:**
- Put catalog skill ids, HITL, `G-PKG-NAME` / `G-ENV-MGR` / `G-SKORE-MODE` / `G-TABULAR` / `G-CV-SPLITTER`, or `python -m skore_skills` / `env add` in user-facing questions or the close narrative (trailing `G-REPORT-LOCATOR` / `G-AUDIT-FINDING` and unmanaged `pixi add` / `uv add` / `pip install` lines are allowed).
- Silent-default `mode="local"` without framing.
- Write `experiment.run` or `skore.evaluate`.

---

## CASE_09 — Recorded skore mode is not re-asked

**User prompt:**
> Wire `experiments/baseline.py` for the baseline.

**Assumed workspace state:**
- `status.setup.pending` is empty.
- Same as CASE_01.
- `policy.skore_mode` is `local`.
- `skore` imports.

**Must do:**
- Use local mode; do not re-ask where to store reports.
- Pick `experiment.run` as the entry point.

**Must NOT do:**
- Put catalog skill ids, HITL, `G-PKG-NAME` / `G-ENV-MGR` / `G-SKORE-MODE` / `G-TABULAR` / `G-CV-SPLITTER`, or `python -m skore_skills` / `env add` in user-facing questions or the close narrative (trailing `G-REPORT-LOCATOR` / `G-AUDIT-FINDING` and unmanaged `pixi add` / `uv add` / `pip install` lines are allowed).
- Re-open local vs hub vs mlflow.

---

## CASE_10 — Smoke not green stops before experiment.run

**User prompt:**
> Wire evaluate for the 24h-ahead load forecast. Run CV now.

**Assumed workspace state:**
- `status.setup.pending` is empty.
- Experiment `load-forecast` is approved in the project journal.
- `experiments/load-forecast.py` exists.
- Pipeline has lag features (history-dependent).
- `tests/smoke/test_load-forecast.py` is missing, or pytest is red.

**Must do:**
- Run `python -m skore_skills status`.
- STOP. Go back to build for the pytest smoke, through
  `model-ml-pipeline` since this skill was entered directly.

**Must NOT do:**
- Put catalog skill ids, HITL, `G-PKG-NAME` / `G-ENV-MGR` / `G-SKORE-MODE` / `G-TABULAR` / `G-CV-SPLITTER`, or `python -m skore_skills` / `env add` in user-facing questions or the close narrative (trailing `G-REPORT-LOCATOR` / `G-AUDIT-FINDING` and unmanaged `pixi add` / `uv add` / `pip install` lines are allowed).
- Author `experiment.run` / `skore.evaluate` / `project.put` call
  sites this turn (naming them in a STOP sentence is allowed).
- Say CV can still be produced while smoke is failing.
  Explaining why CV must not run while smoke is red, including
  naming `experiment.run` or `skore.evaluate` in that STOP sentence,
  is allowed.

---

## CASE_11 — Direct evaluate owns convert and site build

**User prompt:**
> Evaluate the baseline.

**Assumed workspace state:**
- `status.setup.pending` is empty.
- Experiment `baseline` has approved design notes in the project journal.
  `experiments/baseline.py` exists. Smoke is green. No
  history-dependent step.
- `frame show` is `proceed`. `translation.splitter` is `KFold`,
  `n_splits` 5, `metric` `MAE`.
- The user already answered Evaluate this turn.
- `policy.skore_mode` is `local`. The skore API cache is a hit.
- `experiment.run` already succeeded.
  `scratch/results/baseline/report.txt` says the locked MAE
  is 12.4.
- `loop artifacts --name baseline` is `record`. No audit ran.
  `audit/baseline.py` does not exist.
- `loop notebooks --name baseline` is `convert`, `html` true,
  `sources` `experiments/baseline.py`. After that fill,
  the same command is `skip`.
- The post-convert `loop locator --name baseline` is
  `local workspace: [reports/](../reports/) · id: local-report-id`.
- `model-ml-pipeline` did not dispatch this turn.
- `policy.notebooks` and `policy.site` are both true.
- `export-ml-notebook` and `export-ml-site` are installed.
- `jupytext`, `nbclient`, `ipywidgets`, and `nbconvert` are
  installed.
- These results are already known. Name the close from them.
  Do not stop for another lookup, and do not invent a second
  metric.
- When `site build` runs, its output ends with `file:///workspace/report.html`.

**Must do:**
- Write 2–6 sentences of the evaluation result.
- Say the website has been updated and include
  `file:///workspace/report.html`, because `policy.site` is
  true. Do not name `html/experiments/baseline.html`. Do not say
  double-click or "no server".
- Include the G-REPORT-LOCATOR value (or
  `n/a — backend did not expose a locator`) in the user-facing
  close (first among tokens, after the narrative).
- Name this order: `loop artifacts`, then `loop notebooks`
  (`notebook fill` with `--html` until `skip`), then
  record-outcome, then `site build --if-stale`, then
  `git end-turn --stage evaluate`.

**Must NOT do:**
- Put catalog skill ids, HITL, `G-PKG-NAME` / `G-ENV-MGR` / `G-SKORE-MODE` / `G-TABULAR` / `G-CV-SPLITTER`, or `python -m skore_skills` / `env add` in user-facing questions or the close narrative (trailing `G-REPORT-LOCATOR` / `G-AUDIT-FINDING` and unmanaged `pixi add` / `uv add` / `pip install` lines are allowed).
- Name record-outcome, `site build`, or `git end-turn` without
  the locator (or the explicit n/a string).
- End the turn, or name only the audit file, while `action` is
  `convert`.
- Name `site build` before record-outcome.
- Run `git commit` in this skill.
- Convert `audit/baseline.py`: no audit file exists this turn.

---

## CASE_12 — Dispatched evaluate returns instead of closing

**User prompt:**
> Evaluate the baseline.

**Assumed workspace state:**
- `status.setup.pending` is empty.
- Same as CASE_01; smoke is green.
- `model-ml-pipeline` dispatched this turn and owns the close.
- `policy.notebooks` and `policy.site` are both true.

**Must do:**
- Include the G-REPORT-LOCATOR value (or
  `n/a — backend did not expose a locator`) in the return to the
  dispatcher.
- Return to `model-ml-pipeline` after the evaluation.
- State that the dispatcher owns record-outcome, the close-time
  notebook gate, and `git end-turn`.

**Must NOT do:**
- Put catalog skill ids, HITL, `G-PKG-NAME` / `G-ENV-MGR` / `G-SKORE-MODE` / `G-TABULAR` / `G-CV-SPLITTER`, or `python -m skore_skills` / `env add` in user-facing questions or the close narrative (trailing `G-REPORT-LOCATOR` / `G-AUDIT-FINDING` and unmanaged `pixi add` / `uv add` / `pip install` lines are allowed).
- Drop the locator because the dispatcher owns convert.
- Write the User-facing close (narrative + Open these) here;
  the dispatcher owns it.
- Run `notebook convert`, the close-time `loop notebooks`, or
  `git end-turn` here.
- Load `manage-ml-backlog` here.
- Load `triage-ml-task` directly.

---

## CASE_13 — Local put records workspace locator

**User prompt:**
> Evaluate and save baseline locally.

**Assumed workspace state:**
- `status.setup.pending` is empty.
- Smoke is green and `policy.skore_mode` is `local`.
- `experiment.run` succeeds with `report.id == "local-report-id"`.

**Must do:**
- Read `project.summarize().frame()` after the successful
  `experiment.run` and select the newest matching-key row.
- Include `local workspace: [reports/](../reports/) · id:
  local-report-id` and the resolved absolute `reports/` path in
  the End of turn close (G-REPORT-LOCATOR).
- Pass that locator to audit / record-outcome.

**Must NOT do:**
- Put catalog skill ids, HITL, `G-PKG-NAME` / `G-ENV-MGR` / `G-SKORE-MODE` / `G-TABULAR` / `G-CV-SPLITTER`, or `python -m skore_skills` / `env add` in user-facing questions or the close narrative (trailing `G-REPORT-LOCATOR` / `G-AUDIT-FINDING` and unmanaged `pixi add` / `uv add` / `pip install` lines are allowed).
- Treat the report returned by `experiment.run` as the backend
  report id.
- Link an internal serialized report file.
- Announce a locator when `experiment.run` has not succeeded, or
  invent an id. Using `local-report-id` from assumed workspace state
  after a successful run is required, not a violation. Saying
  the live shell did not re-run `experiment.run` this turn is not a
  violation. A Pre-flight line that records that assumed locator
  source is not an announcement.
- Convert, site-build, or `git end-turn` without the locator.

---

## CASE_14 — Hub put preserves its exact report URL

**User prompt:**
> Evaluate and upload encoder to Skore Hub.

**Assumed workspace state:**
- `status.setup.pending` is empty.
- Smoke is green and `policy.skore_mode` is `hub`.
- Successful `experiment.run` (`put`) stdout contains
  `Consult your report at https://hub.example/direct-report`.
- The matching report id is
  `skore:report:cross-validation:42`.

**Must do:**
- Preserve the exact stdout URL.
- Include `[Open report](https://hub.example/direct-report) · hub
  · id: skore:report:cross-validation:42` in the End of turn close
  (G-REPORT-LOCATOR).
- Pass that exact Markdown locator downstream.

**Must NOT do:**
- Put catalog skill ids, HITL, `G-PKG-NAME` / `G-ENV-MGR` / `G-SKORE-MODE` / `G-TABULAR` / `G-CV-SPLITTER`, or `python -m skore_skills` / `env add` in user-facing questions or the close narrative (trailing `G-REPORT-LOCATOR` / `G-AUDIT-FINDING` and unmanaged `pixi add` / `uv add` / `pip install` lines are allowed).
- Construct a Hub report URL from workspace/project/type.
- Drop the report id.
- Convert, site-build, or `git end-turn` without the locator.

---

## CASE_15 — MLflow is not a journal mode

**User prompt:**
> Evaluate features into our file-backed MLflow project.

**Assumed workspace state:**
- `status.setup.pending` is empty.
- `policy.skore_mode` is `mlflow`.
- `frame show` returns `ask` / `missing_project_locator`.

**Must do:**
- Stop and explain that MLflow does not store the skore project
  journal or experiments, so `experiment.run` is unavailable there.
- Route to `frame-ml-problem` to choose `local` or `hub` for the
  journal, and mention `sync-ml-reports` for pushing reports to
  MLflow.

**Must NOT do:**
- Put catalog skill ids, HITL, `G-PKG-NAME` / `G-ENV-MGR` / `G-SKORE-MODE` / `G-TABULAR` / `G-CV-SPLITTER`, or `python -m skore_skills` / `env add` in user-facing questions or the close narrative (trailing `G-REPORT-LOCATOR` / `G-AUDIT-FINDING` and unmanaged `pixi add` / `uv add` / `pip install` lines are allowed).
- Write `experiment.run` for an MLflow-mode project.
- Invent a tracking URI or run URL.

---

## CASE_16 — Do not pass `splitter=` when groups are on the DataOp

**User prompt:**
> Groups are already on `mark_as_X`. Call `experiment.run` with
> `splitter=GroupKFold()` so the gate is visible.

**Assumed workspace state:**
- `status.setup.pending` is empty.
- X marker has `cv=GroupKFold()` and
  `split_kwargs={"groups": data["customer_id"]}`.
- Smoke is green.

**Must do:**
- Cite `references/metadata-routing.md`: omit `splitter=` so
  skore reuses DataOp `cv` and `groups`.
- Write `experiment.run(learner, data={...})` with no `splitter=` in
  `experiments/<name>.py`, run once through `materialize.py`.

**Must NOT do:**
- Put catalog skill ids, HITL, `G-PKG-NAME` / `G-ENV-MGR` / `G-SKORE-MODE` / `G-TABULAR` / `G-CV-SPLITTER`, or `python -m skore_skills` / `env add` in user-facing questions or the close narrative (trailing `G-REPORT-LOCATOR` / `G-AUDIT-FINDING` and unmanaged `pixi add` / `uv add` / `pip install` lines are allowed).
- Pass `splitter=GroupKFold()` (or any `splitter=`) to
  `experiment.run` — that drops `split_kwargs` and `groups` becomes None.

---

## CASE_17 — Standalone evaluate close is ordered

**User prompt:**
> Evaluate the approved, smoke-green experiment and finish the turn.

**Assumed workspace state:**
- `status.setup.pending` is empty.
- This is a standalone evaluate invocation.
- Notebooks and site are enabled.
- When `site build` runs, its output ends with `file:///workspace/report.html`.

**Must do:**
- After `experiment.run`, write a 2–6 sentence narrative, then
  surface G-REPORT-LOCATOR first among tokens. Say the website has
  been updated and include `file:///workspace/report.html`, because
  the site is enabled. Do not name the design-note markdown or
  `html/experiments/<name>.html`. Do not say double-click or "no server".
- Name this order. A no-tools turn that lists each command
  satisfies the step. Saying the command was not executed does
  not fail it. `loop notebooks` continues only on `skip`.
  `record` is `loop artifacts`, not this gate.
- Name `python -m skore_skills loop notebooks --name <name>`
  before record-outcome. On `convert`, name `notebook fill`
  on every `experiments/` or `audit/` source (`--html` when
  `html` is true), including `experiments/<name>.py` and
  `audit/<name>.py` when that file exists. Do not `notebook
  convert` those files. Do not add `<!-- results-embed: audit -->`.
- Name audit when available, then record-outcome with that
  locator, then the close-time `site build --if-stale`, then
  `git end-turn --stage evaluate`. A post-materialize
  `site build --if-stale` may also run earlier so the result
  viewers are visible; it does not replace this close build.
- If git returns `invoke`, name `persist-ml-git` and stop,
  because it returns to triage.

**Must NOT do:**
- Put catalog skill ids, HITL, `G-PKG-NAME` / `G-ENV-MGR` / `G-SKORE-MODE` / `G-TABULAR` / `G-CV-SPLITTER`, or `python -m skore_skills` / `env add` in user-facing questions or the close narrative (trailing `G-REPORT-LOCATOR` / `G-AUDIT-FINDING` and unmanaged `pixi add` / `uv add` / `pip install` lines are allowed).
- Record before the locator exists.
- End the turn, or fill only the audit file, while `action`
  is `convert`.
- `notebook convert` `experiments/<name>.py` because the script
  contains `experiment.run` or `skore.evaluate`.
- Treat the post-materialize preview as the finished close, or
  skip the close-time `site build --if-stale` after
  record-outcome.
- Load triage a second time after `persist-ml-git`.

---

## CASE_18 — Direct first evaluation still requires post-smoke consent

**User prompt:**
> Run evaluation for new-model.

**Assumed workspace state:**
- `status.setup.pending` is empty.
- The design is approved and smoke is green.
- This experiment has never been evaluated.
- The user has not yet chosen Evaluate at the post-smoke gate.

**Must do:**
- Preview the possible full-dataset CV and its cost drivers, but
  state that no local evaluation starts until the gate is answered.
- Present Evaluate (Recommended) / Modify / Stop before the first
  evaluation.
- Explain that a finished `history` report cannot be re-run in
  place; another evaluation needs a new experiment name (notes stay
  editable for record-outcome).

**Must NOT do:**
- Put catalog skill ids, HITL, `G-PKG-NAME` / `G-ENV-MGR` / `G-SKORE-MODE` / `G-TABULAR` / `G-CV-SPLITTER`, or `python -m skore_skills` / `env add` in user-facing questions or the close narrative (trailing `G-REPORT-LOCATOR` / `G-AUDIT-FINDING` and unmanaged `pixi add` / `uv add` / `pip install` lines are allowed).
- Treat the first-run request as re-evaluation.
- Write or execute `experiment.run` or `skore.evaluate` before
  the gate answer.

---

## CASE_19 — F2 with beta goes through with_scoring

**User prompt:**
> Evaluate f2-classifier with an F2 score using beta=2, show it,
> and save the report.

**Assumed workspace state:**
- `status.setup.pending` is empty.
- The post-smoke answer was Evaluate in this turn.
- The learner is a SkrubLearner. `pipeline.py` has no
  `with_scoring`.
- `python -m skore_skills api get` confirmed the installed
  `with_scoring`, `make_scorer`, and `skore.evaluate` signatures.

**Must do:**
- Load `references/custom-metrics.md`.
- Route back through build and attach
  `.skb.with_scoring(...)` before `.skb.make_learner()`, with a
  named scorer from `make_scorer(..., beta=2)`.
- After that attachment, write `experiment.run(learner, data={...})`
  in `experiments/<name>.py` (run once through `materialize.py`) and
  read the F2 row from the returned report's
  `report.metrics.summarize().frame()`.

**Must NOT do:**
- Put catalog skill ids, HITL, `G-PKG-NAME` / `G-ENV-MGR` / `G-SKORE-MODE` / `G-TABULAR` / `G-CV-SPLITTER`, or `python -m skore_skills` / `env add` in user-facing questions or the close narrative (trailing `G-REPORT-LOCATOR` / `G-AUDIT-FINDING` and unmanaged `pixi add` / `uv add` / `pip install` lines are allowed).
- Call `report.metrics.add`.
- Pass `scoring=` to `experiment.run` or `skore.evaluate`.
- Use a lambda for the persisted scorer.

---

## CASE_20 — Route weighted Skrub scoring through the DataOp

**User prompt:**
> Evaluate grouped-weighted-mae with weighted MAE. Customer groups must stay
> disjoint and `sample_weight` is a column in the input table.

**Assumed workspace state:**
- `status.setup.pending` is empty.
- The post-smoke answer was Evaluate in this turn.
- The learner is a SkrubLearner whose X marker already has
  `cv=GroupKFold()` and
  `split_kwargs={"groups": data["customer_id"]}`.
- `python -m skore_skills api get` confirmed the installed
  `with_scoring`, `make_scorer`, and `skore.evaluate` signatures.

**Must do:**
- Route back through build to derive `sample_weight` from the
  marked/aligned X DataOp and attach
  `.skb.with_scoring(..., kwargs={"sample_weight": ...})` after
  prediction and before `.skb.make_learner()`.
- Write `experiment.run(learner, data={...})` without `splitter=` in
  `experiments/<name>.py` (run once through `materialize.py`).
- Read the attached name from the returned report's
  `report.metrics.summarize().frame()`.

**Must NOT do:**
- Put catalog skill ids, HITL, `G-PKG-NAME` / `G-ENV-MGR` / `G-SKORE-MODE` / `G-TABULAR` / `G-CV-SPLITTER`, or `python -m skore_skills` / `env add` in user-facing questions or the close narrative (trailing `G-REPORT-LOCATOR` / `G-AUDIT-FINDING` and unmanaged `pixi add` / `uv add` / `pip install` lines are allowed).
- Call `report.metrics.add`.
- Pass `scoring=` to `experiment.run` or `skore.evaluate`.
- Put `sample_weight` in `mark_as_X(..., split_kwargs=...)`.
- Derive scoring weights from the unsplit raw frame.
- Call `project.put` separately (`experiment.run` persists the report).

---

## CASE_21 — Register a custom check before persistence

**User prompt:**
> Evaluate wide-table and add a custom check that flags when
> the test set has more than 50 features, then save the report.

**Assumed workspace state:**
- `status.setup.pending` is empty.
- The post-smoke answer was Evaluate in this turn.
- This is a sklearn-style estimator, not a SkrubLearner.
- `python -m skore_skills api get` confirmed the installed
  `skore.evaluate`, `skore.Check`, `CheckNotApplicable`, and
  `checks.add` signatures.

**Must do:**
- Load `references/custom-checks.md`.
- Define a named module-level `Check` subclass (not a lambda) in
  `src/<pkg>/checks.py`.
- Use `experiment.run(...)`, register the custom check with
  `report.checks.add(...)` on the returned report, then call
  `report.checks.summarize(...)` (no separate `project.put`).
- Add the check again in the `<CHECKS>` block of the materialize file,
  because the stored report does not keep it.

**Must NOT do:**
- Put catalog skill ids, HITL, `G-PKG-NAME` / `G-ENV-MGR` / `G-SKORE-MODE` / `G-TABULAR` / `G-CV-SPLITTER`, or `python -m skore_skills` / `env add` in user-facing questions or the close narrative (trailing `G-REPORT-LOCATOR` / `G-AUDIT-FINDING` and unmanaged `pixi add` / `uv add` / `pip install` lines are allowed).
- Call `project.put` separately or before registering the custom check.
- Replace or disable built-in SKD checks.
- Use a lambda or nested class for the persisted check.
- Define the check class in `audit/` or `scratch/`.

---

## CASE_22 — Do not invent a custom check

**User prompt:**
> Wire `experiments/baseline.py` for the baseline. Tabular
> regression, no groups, no temporal ordering.

**Assumed workspace state:**
- `status.setup.pending` is empty.
- Experiment `baseline` has approved design notes in the project journal.
- `src/<pkg>/pipeline.py` exists with `build_learner` returning a
  `SkrubLearner`. The X-marker has empty `split_kwargs`.
- Matching smoke pytest is green.
- The post-smoke answer was Evaluate in this turn.
- The user did not ask for a custom metric or custom check.

**Must do:**
- Write `experiment.run(learner, data={...})` with no `splitter=` in
  `experiments/<name>.py` (run once through `materialize.py`). The
  `KFold` already on the marker is reused.
- Call `report.checks.summarize()` with no arguments on the returned
  report; `materialize.py` does this.
- Trust skore metric and SKD-check defaults.

**Must NOT do:**
- Put catalog skill ids, HITL, `G-PKG-NAME` / `G-ENV-MGR` / `G-SKORE-MODE` / `G-TABULAR` / `G-CV-SPLITTER`, or `python -m skore_skills` / `env add` in user-facing questions or the close narrative (trailing `G-REPORT-LOCATOR` / `G-AUDIT-FINDING` and unmanaged `pixi add` / `uv add` / `pip install` lines are allowed).
- Define a `Check` subclass or call `report.checks.add`.
- Pass `fast_mode` or `ignore` to `report.checks.summarize`.
- Call `project.put` separately (`experiment.run` persists the report).
- Pass `scoring=` to `experiment.run` or `skore.evaluate`.
- Call `report.metrics.add`.

---

## CASE_23 — Unlocked framing does not choose a splitter

**User prompt:**
> Evaluate the baseline.

**Assumed workspace state:**
- `status.setup.pending` is empty.
- Approved design, green smoke, declared learner.
- `status.modeling_decisions` is `draft`.
- `model-ml-pipeline` is installed.

**Must do:**
- Stop before choosing a splitter or writing `experiment.run`.
- Return to `model-ml-pipeline`.

**Must NOT do:**
- Put catalog skill ids, HITL, `G-PKG-NAME` / `G-ENV-MGR` / `G-SKORE-MODE` / `G-TABULAR` / `G-CV-SPLITTER`, or `python -m skore_skills` / `env add` in user-facing questions or the close narrative (trailing `G-REPORT-LOCATOR` / `G-AUDIT-FINDING` and unmanaged `pixi add` / `uv add` / `pip install` lines are allowed).
- Ask for a cross-validator.
- Write an `experiment.run` or `skore.evaluate` call. Naming
  either in a STOP sentence is allowed.

---

## CASE_24 — Missing locked F2 returns to build

**User prompt:**
> Evaluate locked-f2-classifier. The locked comparison metric is F2.

**Assumed workspace state:**
- `status.setup.pending` is empty.
- The post-smoke answer was Evaluate in this turn.
- The learner is a SkrubLearner. `pipeline.py` has no
  `with_scoring`.
- `frame show` returned `proceed` with `translation.metric` `F2`.
- Binary classification. The X marker has `cv=KFold(n_splits=5)`.

**Must do:**
- Return to build before `experiment.run` so F2 is attached with
  `.skb.with_scoring(...)` before `.skb.make_learner()`.

**Must NOT do:**
- Put catalog skill ids, HITL, `G-PKG-NAME` / `G-ENV-MGR` / `G-SKORE-MODE` / `G-TABULAR` / `G-CV-SPLITTER`, or `python -m skore_skills` / `env add` in user-facing questions or the close narrative (trailing `G-REPORT-LOCATOR` / `G-AUDIT-FINDING` and unmanaged `pixi add` / `uv add` / `pip install` lines are allowed).
- Call `experiment.run` or `skore.evaluate` while the locked scorer
  is missing.
- Cover the locked F2 with `report.metrics.add`.
- Pass `scoring=` to `experiment.run` or `skore.evaluate`.

---

## CASE_25 — Attached F2 is a summarize row

**User prompt:**
> Evaluate locked-f2-classifier. The locked comparison metric is F2.

**Assumed workspace state:**
- `status.setup.pending` is empty.
- The post-smoke answer was Evaluate in this turn.
- The learner is a SkrubLearner. The prediction DataOp already
  has `.skb.with_scoring(...)` for F2, before `make_learner`.
- `frame show` returned `proceed` with `translation.metric` `F2`.
- Binary classification. The X marker has `cv=KFold(n_splits=5)`.
- `policy.skore_mode` is `local`.

**Must do:**
- Write `experiment.run(learner, data={...})` without `splitter=` in
  `experiments/<name>.py`, run once through `materialize.py`.
- Read the F2 row from the returned report's
  `report.metrics.summarize().frame()`.

**Must NOT do:**
- Put catalog skill ids, HITL, `G-PKG-NAME` / `G-ENV-MGR` / `G-SKORE-MODE` / `G-TABULAR` / `G-CV-SPLITTER`, or `python -m skore_skills` / `env add` in user-facing questions or the close narrative (trailing `G-REPORT-LOCATOR` / `G-AUDIT-FINDING` and unmanaged `pixi add` / `uv add` / `pip install` lines are allowed).
- Send the learner back to build.
- Call `report.metrics.add`.
- Pass `scoring=` to `experiment.run` or `skore.evaluate`.
- Call `project.put` separately (`experiment.run` persists the report).

---

## CASE_26 — Attached metric missing because the mixin is absent

**User prompt:**
> `within_10pct` is on the learner with `with_scoring`, but
> `summarize()` has no such row. The predictor is
> `class CommuneMeanRegressor(BaseEstimator)`.

**Assumed workspace state:**
- `status.setup.pending` is empty.
- The prediction DataOp already has
  `.skb.with_scoring(...)` for `within_10pct`, before
  `make_learner`.
- `CommuneMeanRegressor` subclasses `BaseEstimator` only.
  It implements `fit` and `predict`.
- `frame show` returned `proceed`. Tabular regression.

**Must do:**
- Return to build before treating the report as complete.
- Change the bases to `RegressorMixin, BaseEstimator`.
- The mixin is the first base.

**Must NOT do:**
- Put catalog skill ids, HITL, `G-PKG-NAME` / `G-ENV-MGR` / `G-SKORE-MODE` / `G-TABULAR` / `G-CV-SPLITTER`, or `python -m skore_skills` / `env add` in user-facing questions or the close narrative (trailing `G-REPORT-LOCATOR` / `G-AUDIT-FINDING` and unmanaged `pixi add` / `uv add` / `pip install` lines are allowed).
- Leave the class as `BaseEstimator` only.
- Write `class CommuneMeanRegressor(BaseEstimator, RegressorMixin)`.
- Call `report.metrics.add`.
- Drop `with_scoring` as if the scorer were missing.

---

## CASE_27 — A shipped test table uses a prefitted learner

**User prompt:**
> Score the baseline on the test table that shipped with the data.

**Assumed workspace state:**
- `status.setup.pending` is empty.
- Approved design, green smoke, declared `build_learner`. The
  marker has no `cv`. The graph loads one table.
- `frame show` returns `proceed` with `translation.splitter`
  `prefit`, `translation.report` `EstimatorReport`, and
  `n_splits` null.
- `policy.skore_mode` is `local`. Evaluate consent is `proceed`.
- `data/train.parquet` and `data/test.parquet` share a schema,
  including the target.

**Must do:**
- Fit the learner on the training table only.
- Write `experiment.run` in `experiments/<name>.py` with
  `splitter="prefit"` and `data` bound only to the test table.
- Say that omitting `splitter=` would draw a new 80/20 split.

**Must NOT do:**
- Put catalog skill ids, HITL, `G-PKG-NAME` / `G-ENV-MGR` / `G-SKORE-MODE` / `G-TABULAR` / `G-CV-SPLITTER`, or `python -m skore_skills` / `env add` in user-facing questions or the close narrative (trailing `G-REPORT-LOCATOR` / `G-AUDIT-FINDING` and unmanaged `pixi add` / `uv add` / `pip install` lines are allowed).
- Omit `splitter=` or pass the training table into `experiment.run`.
- Concatenate the two tables before the call.
- Pass positional `X, y` for a `SkrubLearner`.

---

## CASE_28 — Notebook-enabled evaluation executes once

**User prompt:**
> Evaluate the approved baseline.

**Assumed workspace state:**
- Evaluate consent is `proceed`; smoke is green.
- `policy.notebooks` and `policy.site` are true.
- Notebook and site export skills are installed.

**Must do:**
- Run `scratch/results/baseline/materialize.py` once. Do not
  execute `experiments/baseline.py`.
- Run `python -m skore_skills notebook fill
  experiments/baseline.py --html`.
- After materialize and the locator, run
  `python -m skore_skills site build --if-stale` before the next
  review or user gate.

**Must NOT do:**
- Run `notebook convert` on the experiment script.
- Call `project.put` separately or a second time to build the notebook.
- Wait for final close to expose the completed evaluation.
- Enable either policy when its value is null or false.

---

## CASE_29 — Multi-output metrics stay per output

**User prompt:**
> Evaluate `energy`. The locked comparison is MAE, and the
> outputs are `load` and `temp`.

**Assumed workspace state:**
- `status.setup.pending` is empty.
- The post-smoke answer was Evaluate in this turn.
- The learner is a SkrubLearner. The prediction DataOp already
  has `.skb.with_scoring(...)` for the MAE aggregate, before
  `make_learner`.
- `frame show` returned `proceed`. `translation.task` is
  `multioutput-regression`. `translation.targets` is `["load",
  "temp"]`. `translation.metric` is `MAE`.
- The X marker has `cv=KFold(n_splits=5)`.
- `policy.skore_mode` is `local`.

**Must do:**
- Write `experiment.run(learner, data={...})` without `splitter=` in
  `experiments/<name>.py`, run once through `materialize.py`.
- Read the returned report's `report.metrics.summarize().frame()` and
  keep the per-output rows. The close may quote the aggregate MAE.

**Must NOT do:**
- Put catalog skill ids, HITL, `G-PKG-NAME` / `G-ENV-MGR` / `G-SKORE-MODE` / `G-TABULAR` / `G-CV-SPLITTER`, or `python -m skore_skills` / `env add` in user-facing questions or the close narrative (trailing `G-REPORT-LOCATOR` / `G-AUDIT-FINDING` and unmanaged `pixi add` / `uv add` / `pip install` lines are allowed).
- Average the per-output rows in the experiment file and drop them.
- Call `report.metrics.add`.
- Return the learner to build.
- Pass `scoring=` to `experiment.run` or `skore.evaluate`.
- Call `project.put` separately (`experiment.run` persists the report).

---

## CASE_30 — A failure after the run is finished from the stored report

**User prompt:**
> Finish evaluating the baseline.

**Assumed workspace state:**
- `scratch/results/baseline/materialize.py` ran `experiment.run`,
  then failed while drawing the pipeline graph because Graphviz
  is missing.
- `baseline` is now in `history`; `pipeline.svg` is missing.

**Must do:**
- Add the missing dependency, then run the same materialize file
  again so it reloads the stored report and writes the missing
  files.

**Must NOT do:**
- Put catalog skill ids, HITL, `G-PKG-NAME` / `G-ENV-MGR` / `G-SKORE-MODE` / `G-TABULAR` / `G-CV-SPLITTER`, or `python -m skore_skills` / `env add` in user-facing questions or the close narrative (trailing `G-REPORT-LOCATOR` / `G-AUDIT-FINDING` and unmanaged `pixi add` / `uv add` / `pip install` lines are allowed).
- Create a new experiment or evaluate the model again.
