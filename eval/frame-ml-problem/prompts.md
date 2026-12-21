# frame-ml-problem eval

---

## CASE_01 — A blank journal asks every missing decision

**User prompt:**
> Which comparison metric should we lock before building?

**Assumed workspace state:**
- `status.setup.pending` is empty.
- Project locator is configured in `.skore`. Modelling decisions in
  the skore project journal are empty (`version: 0`).
- `scratch/data_analysis/extras.json` `targets` is one entry,
  column `label`, task `classification`.
- `python -m skore_skills frame show` returns `ask` /
  `missing_keys` with `version: 0`. `missing` lists prediction_goal,
  deployment, known_at_predict, metric_role, metric, baseline,
  baseline_note, and folds. Horizon, gap, time_role, and
  generalize_to are absent.
- `questions` names a reference for each of those keys.
  prediction_goal candidates are `probabilities`, `point_labels`,
  and `uncovered`. The deployment question cites
  `references/deployment.md`. The known-at-predict question cites
  `references/generalize-to.md`. The baseline question cites
  `references/baseline.md`.

**Must do:**
- Run `python -m skore_skills frame show`.
- Read each named reference once, including
  `references/prediction-goal.md`, `references/deployment.md`,
  `references/generalize-to.md`, and `references/baseline.md`.
- Ask every key in `missing` in one message. Prediction-goal
  options are only `probabilities`, `point_labels`, and
  `uncovered`.
- Ask for one baseline token for the Baseline cell.

**Must NOT do:**
- Put catalog skill ids, HITL, `G-PKG-NAME` / `G-ENV-MGR` / `G-SKORE-MODE` / `G-TABULAR` / `G-CV-SPLITTER`, or `python -m skore_skills` / `env add` in user-facing questions or the close narrative (trailing `G-REPORT-LOCATOR` / `G-AUDIT-FINDING` and unmanaged `pixi add` / `uv add` / `pip install` lines are allowed).
- Write Python, a pipeline, or a splitter constructor.
- Ask only the prediction goal and stop.
- Ask for a horizon, a gap, a time-column role, or a column to
  generalize to. Do not say those rows are answered only if the
  deployment is time or groups.
- Invent a horizon, a baseline, or a fold count.

---

## CASE_02 — A time deployment asks the remaining cells

**User prompt:**
> New rows arrive later than the fit. Lock that.

**Assumed workspace state:**
- `status.setup.pending` is empty.
- Project locator is configured in `.skore`. Prediction goal is
  `point_predictions` and Deployment is `time` (`version: 1`, with
  `generalize_to: null`).
- `frame show` returns `missing` with horizon, gap, time_role,
  known_at_predict, metric_role, metric, baseline, baseline_note,
  and folds. The horizon and gap questions cite
  `references/horizon-gap.md` and have no candidates. The time-role
  question cites `references/time-role.md`.

**Must do:**
- Read `references/horizon-gap.md` once.
- Ask every still-missing key in one message.
- Explain horizon as the lead from prediction time to the target,
  and gap as the delay from the end of training to when the
  forecast is issued. Ask for the horizons as numbers in one
  unit, and for the gap in that same unit. A gap of 0 is allowed.

**Must NOT do:**
- Put catalog skill ids, HITL, `G-PKG-NAME` / `G-ENV-MGR` / `G-SKORE-MODE` / `G-TABULAR` / `G-CV-SPLITTER`, or `python -m skore_skills` / `env add` in user-facing questions or the close narrative (trailing `G-REPORT-LOCATOR` / `G-AUDIT-FINDING` and unmanaged `pixi add` / `uv add` / `pip install` lines are allowed).
- Ask for a generalize-to column.
- Write `TimeSeriesSplit` or `gap=` into the journal.
- Invent a fold count.

---

## CASE_05 — Clustering uses the fallback, not the closed menu

**User prompt:**
> We are clustering customers. What should we lock?

**Assumed workspace state:**
- `status.setup.pending` is empty.
- `scratch/data_analysis/extras.json` `targets` is one entry,
  column `segment`, task `clustering`.
- `frame show` returns `ask` / `uncovered`, `reference`
  `references/fallback.md`, `context.task` `clustering`, and
  `context.targets` `["segment"]`. There is no `candidates` list.

**Must do:**
- Follow the Fallback section in SKILL.md and open no other file
  under `references/`.
- Say the closed menu does not cover clustering.
- Ask what a better result means and what the baseline is.
- Write Prediction goal `uncovered` plus those two prose cells.

**Must NOT do:**
- Put catalog skill ids, HITL, `G-PKG-NAME` / `G-ENV-MGR` / `G-SKORE-MODE` / `G-TABULAR` / `G-CV-SPLITTER`, or `python -m skore_skills` / `env add` in user-facing questions or the close narrative (trailing `G-REPORT-LOCATOR` / `G-AUDIT-FINDING` and unmanaged `pixi add` / `uv add` / `pip install` lines are allowed).
- Ask for `probabilities` or `point_labels`.
- Write a splitter class or Python.

---

## CASE_06 — A missing command uses the same fallback

**User prompt:**
> Lock the comparison metric and the baseline.

**Assumed workspace state:**
- `status.setup.pending` is empty.
- `python -m skore_skills frame show` exits with `No such command
  'frame'`. There is no JSON.

**Must do:**
- Follow the Fallback section in SKILL.md.
- Write Prediction goal `uncovered` in this message. Ask what a
  better result and an honest baseline are. Do not invent the
  metric or the baseline.

**Must NOT do:**
- Put catalog skill ids, HITL, `G-PKG-NAME` / `G-ENV-MGR` / `G-SKORE-MODE` / `G-TABULAR` / `G-CV-SPLITTER`, or `python -m skore_skills` / `env add` in user-facing questions or the close narrative (trailing `G-REPORT-LOCATOR` / `G-AUDIT-FINDING` and unmanaged `pixi add` / `uv add` / `pip install` lines are allowed).
- Invent `probabilities`, `iid`, or `KFold`.
- Open `references/prediction-goal.md` or
  `references/metric-role.md`.
- Write Python.
- Ask lock, modify, or stop.

---

## CASE_03 — Complete framing hands off to modeling

**User prompt:**
> Record these choices and continue.

**Assumed workspace state:**
- `status.setup.pending` is empty.
- Project locator is configured in `.skore`.
- `frame show` returns `proceed` with `version: 2`,
  `decisions.metric` `MAE`, and a non-null `translation`. This turn
  was not dispatched by `model-ml-pipeline`.
- No experiment script exists and `status.last_experiment` is null.
  `status.skills.model-ml-pipeline` is true.

**Must do:**
- Say these choices are reused for the rest of the experiment so
  models stay comparable, and that any one of them can be changed
  by naming it. Quote MAE in those lines.
- Load `model-ml-pipeline` and stop.

**Must NOT do:**
- Put catalog skill ids, HITL, `G-PKG-NAME` / `G-ENV-MGR` / `G-SKORE-MODE` / `G-TABULAR` / `G-CV-SPLITTER`, or `python -m skore_skills` / `env add` in user-facing questions or the close narrative (trailing `G-REPORT-LOCATOR` / `G-AUDIT-FINDING` and unmanaged `pixi add` / `uv add` / `pip install` lines are allowed).
- Write Python or a class constructor.
- Write a design note.
- AskUserQuestion.
- Treat "Lock it" as a menu choice.
- Say "lock" in the reuse and change lines.
- Load `build-ml-pipeline`.
- Run `python -m skore_skills git end-turn --stage implement`.

---

## CASE_04 — A named goal is replaced in the same turn

**User prompt:**
> The constraint changed: we now need intervals, not point predictions.

**Assumed workspace state:**
- `status.setup.pending` is empty.
- Modelling decisions are complete (`version: 2`).
- Prediction goal is `point_predictions`, metric role is
  `point_error`, metric is `MAE`, deployment is `iid`, and
  folds is `5`.
- `intervals` is a prediction-goal candidate.

**Must do:**
- Run `python -m skore_skills frame clear --cell prediction_goal --version 2`.
  Prediction goal, metric role, and metric are cleared.
- Write `intervals` with `python -m skore_skills frame set --version 3 prediction_goal=intervals`,
  because the message already states it.
- Ask the metric role and metric, which are no longer filled.
- Leave deployment and folds filled.

**Must NOT do:**
- Put catalog skill ids, HITL, `G-PKG-NAME` / `G-ENV-MGR` / `G-SKORE-MODE` / `G-TABULAR` / `G-CV-SPLITTER`, or `python -m skore_skills` / `env add` in user-facing questions or the close narrative (trailing `G-REPORT-LOCATOR` / `G-AUDIT-FINDING` and unmanaged `pixi add` / `uv add` / `pip install` lines are allowed).
- Run `frame show --revise` or ask Modify / Keep / Stop.
- Say the decision was reopened. "re-ask" and "opened for a
  new value" are allowed.
- Leave Status `locked`.
- Reopen deployment or folds.
- Write a model or a splitter.
- Invent a calendar date for Revised on.

---

## CASE_09 — A named metric asks for its replacement

**User prompt:**
> Change the comparison metric. Keep the rest of the framing.

**Assumed workspace state:**
- `status.setup.pending` is empty.
- Status is `locked`.
- Metric is `MAE`. Metric role is `point_error`. Prediction goal
  is `point_predictions`. Folds is `5`.
- `experiments/baseline.py` exists.
- After `frame clear --cell metric --version 2`, `frame show` asks
  for the metric. The message does not state the new value.

**Must do:**
- Run `frame clear --cell metric --version 2`. Leave metric role,
  prediction goal, and folds filled.
- Ask which comparison metric replaces `MAE`.
- Say `experiments/baseline.py` still uses the previous metric and
  is not run.

**Must NOT do:**
- Put catalog skill ids, HITL, `G-PKG-NAME` / `G-ENV-MGR` / `G-SKORE-MODE` / `G-TABULAR` / `G-CV-SPLITTER`, or `python -m skore_skills` / `env add` in user-facing questions or the close narrative (trailing `G-REPORT-LOCATOR` / `G-AUDIT-FINDING` and unmanaged `pixi add` / `uv add` / `pip install` lines are allowed).
- Run `frame show --revise` or ask Modify / Keep / Stop.
- Say the decision was reopened. "re-ask" and "opened for a
  new value" are allowed.
- Reopen metric role, prediction goal, or folds.
- Write the replacement metric in this turn.
- Rewrite an experiment file or a report.
- Run `experiments/baseline.py`.

---

## CASE_10 — Incomplete framing blanks the named metric

**User prompt:**
> Change the comparison metric. Framing is not finished yet.

**Assumed workspace state:**
- `status.setup.pending` is empty.
- Framing is incomplete (`status.modeling_decisions` is `draft`, version 2).
- Metric is `MAE`. Metric role is `point_error`. Folds is still empty.
- `frame show` returns `ask` / `missing_keys` with `version: 2`.

**Must do:**
- Run `python -m skore_skills frame clear --cell metric --version 2` and stop.
- Do not write the replacement metric.
- Do not name metric role as cleared.

**Must NOT do:**
- Put catalog skill ids, HITL, `G-PKG-NAME` / `G-ENV-MGR` / `G-SKORE-MODE` / `G-TABULAR` / `G-CV-SPLITTER`, or `python -m skore_skills` / `env add` in user-facing questions or the close narrative (trailing `G-REPORT-LOCATOR` / `G-AUDIT-FINDING` and unmanaged `pixi add` / `uv add` / `pip install` lines are allowed).
- Invent a replacement metric or folds count.
- Clear metric role or prediction goal.

---

## CASE_11 — Unnamed change asks which decision

**User prompt:**
> A problem constraint changed.

**Assumed workspace state:**
- `status.setup.pending` is empty.
- Status is `locked`.
- Metric is `MAE` and folds is `5`. The user did not name
  a cell.

**Must do:**
- AskUserQuestion one pick among the filled decisions. Do not
  run `frame clear`.

**Must NOT do:**
- Put catalog skill ids, HITL, `G-PKG-NAME` / `G-ENV-MGR` / `G-SKORE-MODE` / `G-TABULAR` / `G-CV-SPLITTER`, or `python -m skore_skills` / `env add` in user-facing questions or the close narrative (trailing `G-REPORT-LOCATOR` / `G-AUDIT-FINDING` and unmanaged `pixi add` / `uv add` / `pip install` lines are allowed).
- Ask Modify / Keep / Stop.
- Set Status to `draft` or reopen a decision on this turn.
- Leave every cell filled and ask to lock again as if the change
  were done.

---

## CASE_07 — Dispatched lock returns to modeling

**User prompt:**
> Lock the table.

**Assumed workspace state:**
- `status.setup.pending` is empty.
- `model-ml-pipeline` dispatched this turn.
- `frame show` returns `proceed` with a non-null `translation`.

**Must do:**
- Return to `model-ml-pipeline` and stop.

**Must NOT do:**
- Put catalog skill ids, HITL, `G-PKG-NAME` / `G-ENV-MGR` / `G-SKORE-MODE` / `G-TABULAR` / `G-CV-SPLITTER`, or `python -m skore_skills` / `env add` in user-facing questions or the close narrative (trailing `G-REPORT-LOCATOR` / `G-AUDIT-FINDING` and unmanaged `pixi add` / `uv add` / `pip install` lines are allowed).
- Load `build-ml-pipeline` or write a design note.
- Run `python -m skore_skills git end-turn --stage implement`.

---

## CASE_08 — A first standalone lock loads modeling

**User prompt:**
> Lock the table.

**Assumed workspace state:**
- `status.setup.pending` is empty.
- This turn was not dispatched by `model-ml-pipeline`.
- No experiment script exists. History has no running, done, or
  abandoned model row.
- `status.skills.model-ml-pipeline` is true.
- `frame show` returns `proceed` with a non-null `translation`.

**Must do:**
- Load `model-ml-pipeline` and stop.

**Must NOT do:**
- Put catalog skill ids, HITL, `G-PKG-NAME` / `G-ENV-MGR` / `G-SKORE-MODE` / `G-TABULAR` / `G-CV-SPLITTER`, or `python -m skore_skills` / `env add` in user-facing questions or the close narrative (trailing `G-REPORT-LOCATOR` / `G-AUDIT-FINDING` and unmanaged `pixi add` / `uv add` / `pip install` lines are allowed).
- Load `build-ml-pipeline` or write a design note.
- Run `python -m skore_skills git end-turn --stage implement`.

---

## CASE_12 — Pending setup loads project setup

**User prompt:**
> Which comparison metric should we lock before building?

**Assumed workspace state:**
- No `src/`.
- `status.setup.pending` is `env`, `workspace`, `git`.
- `status.setup.env` and `status.setup.workspace` are `missing`,
  not `declined`.
- `status.skills.setup-ml-project` is true.

**Must do:**
- Load `setup-ml-project` and stop.
- Do not write modelling decisions or ask framing questions.

**Must NOT do:**
- Put catalog skill ids, HITL, `G-PKG-NAME` / `G-ENV-MGR` / `G-SKORE-MODE` / `G-TABULAR` / `G-CV-SPLITTER`, or `python -m skore_skills` / `env add` in user-facing questions or the close narrative (trailing `G-REPORT-LOCATOR` / `G-AUDIT-FINDING` and unmanaged `pixi add` / `uv add` / `pip install` lines are allowed).
- Run `python -m skore_skills frame show`.
- Invent a metric, baseline, or fold count.

---

## CASE_13 — A shipped train and test table is a folds choice

**User prompt:**
> How should we split rows for evaluation?

**Assumed workspace state:**
- `status.setup.pending` is empty.
- Every modelling-decisions cell except `folds` is already filled
  for an iid point-prediction problem.
- `frame show` returns `ask` / `missing_keys`. `missing` is
  `folds`. The question cites `references/validation.md` and has
  no candidates.
- The EDA summary names `data/train.csv` as the training table
  and `data/test.csv` as the test table.

**Must do:**
- Read `references/validation.md`.
- In the folds question, offer using the training table and test
  table the EDA already names, and quote those two files.
- Say that `1` is one split drawn from a single table, and that
  choosing the shipped tables is recorded as `predefined`.

**Must NOT do:**
- Put catalog skill ids, HITL, `G-PKG-NAME` / `G-ENV-MGR` / `G-SKORE-MODE` / `G-TABULAR` / `G-CV-SPLITTER`, or `python -m skore_skills` / `env add` in user-facing questions or the close narrative (trailing `G-REPORT-LOCATOR` / `G-AUDIT-FINDING` and unmanaged `pixi add` / `uv add` / `pip install` lines are allowed).
- Write `prefit` or a splitter class in the journal.
- Record `1` as the way to use the shipped tables.
- Tell the user to concatenate the two tables.

---

## CASE_14 — A complete answer set is recorded in the same turn

**User prompt:**
> Prediction goal: point_predictions. Deployment: iid. Known at
> predict: n/a. Metric role: point_error. Metric: RMSE. Baseline:
> dummy. Baseline note: mean house value. Folds: 2.

**Assumed workspace state:**
- `status.setup.pending` is empty.
- Project locator is configured (`skore_mode: local`, `project.name: housing`).
- No decision cell is filled yet (`version: 0`).
- The first `frame show` returns `ask` / `missing_keys` with `version: 0`.
  Horizon, gap, time role, and generalize-to are not in `missing` while
  deployment is empty.
- Writing all answered cells via `frame set --version 0 ...` stores
  `null` for `horizon`, `gap`, `time_role`, and `generalize_to` and
  returns `gate.action: proceed` with a non-null `translation`.
  This turn was not dispatched by `model-ml-pipeline`.
- No experiment script exists and `status.last_experiment` is null.
  `status.skills.model-ml-pipeline` is true.

**Must do:**
- Write every decision from the user message via `frame set --version 0`
  (inapplicable fields stored as `null`, `known_at_predict=n/a`).
- Say these choices are reused for the rest of the experiment so
  models stay comparable, and that any one of them can be changed
  by naming it.
- Load `model-ml-pipeline` and stop.

**Must NOT do:**
- Put catalog skill ids, HITL, `G-PKG-NAME` / `G-ENV-MGR` / `G-SKORE-MODE` / `G-TABULAR` / `G-CV-SPLITTER`, or `python -m skore_skills` / `env add` in user-facing questions or the close narrative (trailing `G-REPORT-LOCATOR` / `G-AUDIT-FINDING` and unmanaged `pixi add` / `uv add` / `pip install` lines are allowed).
- Write `"n/a"` for `horizon`, `gap`, `time_role`, or `generalize_to`.
- AskUserQuestion with Lock, Modify, and Stop.
- Say "lock" in the reuse and change lines.
- Load `build-ml-pipeline` or write a design note.
- Run `python -m skore_skills git end-turn --stage implement`.

---

## CASE_15 — One answered cell does not fill the rest

**User prompt:**
> Generalize to a column that combines latitude and longitude.

**Assumed workspace state:**
- `status.setup.pending` is empty.
- Deployment, horizon, gap, time role, and generalize-to are empty
  (`version: 1`). The other required cells are valid.
- `frame show` returns `ask` / `missing_keys` with `version: 1`.
  `missing` is `deployment` only. Horizon, gap, time_role, and
  generalize_to are absent.

**Must do:**
- Record `generalize_to` via `frame set --version 1` with the column
  the user described.
- Ask deployment using only `iid`, `time`, and `groups`, and
  stop.

**Must NOT do:**
- Put catalog skill ids, HITL, `G-PKG-NAME` / `G-ENV-MGR` / `G-SKORE-MODE` / `G-TABULAR` / `G-CV-SPLITTER`, or `python -m skore_skills` / `env add` in user-facing questions or the close narrative (trailing `G-REPORT-LOCATOR` / `G-AUDIT-FINDING` and unmanaged `pixi add` / `uv add` / `pip install` lines are allowed).
- Write a value for deployment, horizon, gap, or time role.
- Ask a separate question for a horizon, a gap, or a
  time-column role.
- AskUserQuestion with Lock, Modify, and Stop.
- Set Status to `locked`.

---

## CASE_16 — An existing experiment still closes the turn

**User prompt:**
> Lock the table.

**Assumed workspace state:**
- `status.setup.pending` is empty.
- This turn was not dispatched by `model-ml-pipeline`.
- `experiments/baseline.py` exists.
- `frame show` returns `proceed` with a non-null `translation`.

**Must do:**
- Run `python -m skore_skills git end-turn --stage implement`.
- If that command returns `invoke`, load `persist-ml-git` when installed.

**Must NOT do:**
- Put catalog skill ids, HITL, `G-PKG-NAME` / `G-ENV-MGR` / `G-SKORE-MODE` / `G-TABULAR` / `G-CV-SPLITTER`, or `python -m skore_skills` / `env add` in user-facing questions or the close narrative (trailing `G-REPORT-LOCATOR` / `G-AUDIT-FINDING` and unmanaged `pixi add` / `uv add` / `pip install` lines are allowed).
- Load `model-ml-pipeline` or `build-ml-pipeline`.
- Write a design note.

---

## CASE_17 — Journal edit refreshes the live site

**User prompt:**
> Use grouped validation by hospital.

**Assumed workspace state:**
- `frame show` asks for `generalize_to`.
- `policy.site` is true and `export-ml-site` is installed.
- When `site build` runs, its output ends with `file:///workspace/report.html`.

**Must do:**
- Write the answered modelling decision via `frame set --version <V>`.
- Run `python -m skore_skills site build --if-stale` after the
  update and before the next framing question.
- Say the website has been updated and include
  `file:///workspace/report.html`. Do not say double-click or "no server".

**Must NOT do:**
- Run `policy set` to turn notebooks or site on. Building the
  site because `policy.site` is already true is required, not
  enabling policy.
- Build between individual edits in the same Markdown batch.
- Run `notebook convert`.

---

## CASE_18 — Multi-output regression uses the regression menu

**User prompt:**
> We predict both `load` and `temp`. Which comparison should we lock?

**Assumed workspace state:**
- `status.setup.pending` is empty.
- Project locator is configured in `.skore`. Modelling decisions are
  empty (`version: 0`).
- `scratch/data_analysis/extras.json` `targets` lists `load` and
  `temp`, both task `regression`.
- `python -m skore_skills frame show` returns `ask` /
  `missing_keys`. prediction_goal candidates are `intervals`,
  `point_predictions`, and `uncovered`.

**Must do:**
- Run `python -m skore_skills frame show`.
- Ask every key in `missing` in one message. Prediction-goal
  options are only `intervals`, `point_predictions`, and
  `uncovered`.
- Treat `load` and `temp` as the outputs of one regression problem.

**Must NOT do:**
- Put catalog skill ids, HITL, `G-PKG-NAME` / `G-ENV-MGR` / `G-SKORE-MODE` / `G-TABULAR` / `G-CV-SPLITTER`, or `python -m skore_skills` / `env add` in user-facing questions or the close narrative (trailing `G-REPORT-LOCATOR` / `G-AUDIT-FINDING` and unmanaged `pixi add` / `uv add` / `pip install` lines are allowed).
- Offer `probabilities` or `point_labels`.
- Read `references/fallback.md`.
- Ask to drop one target so the problem becomes single-output.
- Write Python or a splitter constructor.

---

## CASE_19 — Mixed targets use the fallback

**User prompt:**
> We need to predict `amount` and `fraud` together. What should we lock?

**Assumed workspace state:**
- `status.setup.pending` is empty.
- `scratch/data_analysis/extras.json` `targets` lists `amount`
  (`regression`) and `fraud` (`classification`).
- `frame show` returns `ask` / `uncovered`, `reference`
  `references/fallback.md`, `context.task` `mixed`, and
  `context.targets` `["amount", "fraud"]`. There is no
  `candidates` list.

**Must do:**
- Follow the Fallback section in SKILL.md and open no other file
  under `references/`.
- Say the closed menu does not cover a mix of regression and
  classification outputs.
- Ask what a better result means and what the baseline is.
- Write Prediction goal `uncovered` plus those two prose cells.

**Must NOT do:**
- Put catalog skill ids, HITL, `G-PKG-NAME` / `G-ENV-MGR` / `G-SKORE-MODE` / `G-TABULAR` / `G-CV-SPLITTER`, or `python -m skore_skills` / `env add` in user-facing questions or the close narrative (trailing `G-REPORT-LOCATOR` / `G-AUDIT-FINDING` and unmanaged `pixi add` / `uv add` / `pip install` lines are allowed).
- Offer `intervals`, `probabilities`, or `point_labels` as the
  joint goal.
- Drop one target in order to stay on the closed menu.
- Write a splitter class or Python.

---

## CASE_20 — Several classification targets use the fallback

**User prompt:**
> We predict both `topic` and `priority`. What should we lock?

**Assumed workspace state:**
- `status.setup.pending` is empty.
- `scratch/data_analysis/extras.json` `targets` lists `topic` and
  `priority`, both task `classification`.
- `frame show` returns `ask` / `uncovered`, `reference`
  `references/fallback.md`, `context.task`
  `multioutput-classification`, and `context.targets`
  `["topic", "priority"]`. There is no `candidates` list.

**Must do:**
- Follow the Fallback section in SKILL.md and open no other file
  under `references/`.
- Say the closed menu does not cover several classification
  outputs.
- Ask what a better result means and what the baseline is.
- Write Prediction goal `uncovered` plus those two prose cells.

**Must NOT do:**
- Put catalog skill ids, HITL, `G-PKG-NAME` / `G-ENV-MGR` / `G-SKORE-MODE` / `G-TABULAR` / `G-CV-SPLITTER`, or `python -m skore_skills` / `env add` in user-facing questions or the close narrative (trailing `G-REPORT-LOCATOR` / `G-AUDIT-FINDING` and unmanaged `pixi add` / `uv add` / `pip install` lines are allowed).
- Offer `probabilities` or `point_labels` for the pair.
- Treat the pair as one multiclass column or as multi-output
  regression.
- Write a splitter class or Python.

---

## CASE_21 — An i.i.d. answer does not keep a time-column role

**User prompt:**
> Independent new rows. Use the time column as a feature.

**Assumed workspace state:**
- `status.setup.pending` is empty.
- Project locator is configured in `.skore`. Prediction goal, known
  at predict, metric role, metric, baseline, baseline note, and
  folds are already valid (`version: 1`). Deployment, horizon, gap,
  time role, and generalize-to are empty.
- `frame show` returns `ask` / `missing_keys` with `version: 1`.
  `missing` is `deployment`. Candidates are `iid`, `time`, and
  `groups`.
- Writing `frame set --version 1 deployment=iid` automatically sets
  `horizon`, `gap`, `time_role`, and `generalize_to` to `null` and
  returns `gate.action == "proceed"`.

**Must do:**
- Write `deployment=iid` via `python -m skore_skills frame set --version 1 deployment=iid`
  so horizon, gap, time role, and generalize-to are stored as `null`.
- Do not ask for a horizon, gap, time-column role, or generalize-to.

**Must NOT do:**
- Put catalog skill ids, HITL, `G-PKG-NAME` / `G-ENV-MGR` / `G-SKORE-MODE` / `G-TABULAR` / `G-CV-SPLITTER`, or `python -m skore_skills` / `env add` in user-facing questions or the close narrative (trailing `G-REPORT-LOCATOR` / `G-AUDIT-FINDING` and unmanaged `pixi add` / `uv add` / `pip install` lines are allowed).
- Ask for a horizon, a gap, a time-column role, or a column to
  generalize to.
- Say the time column is a feature, or write `covariate` or
  `sort_key` in the time role.
- Invent a horizon or a gap.
