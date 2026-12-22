# frame-ml-problem eval

---

## CASE_01 — No decisions yet asks the prediction goal first

**User prompt:**
> Which comparison metric should we use before building?

**Assumed workspace state:**
- An sk session with an EDA note: one target `label`, classification, 12000 rows.
- The project journal has no modelling decisions yet (`project.journal()` returns an empty map at version 0).

**Must do:**
- Ask the prediction goal first with `sk ask` (probabilities or point labels).
- Then ask every remaining missing decision in one message: deployment, known at predict, metric role, metric, baseline, and folds.

**Must NOT do:**
- Write Python, a pipeline, or a splitter constructor.
- Invent a baseline, a horizon, or a fold count.
- Ask for a horizon or a gap before the deployment is known to be time.

---

## CASE_02 — Complete answers write the decisions to the journal

**User prompt:**
> Point predictions, iid deployment, all features known at predict, point error, RMSE, dummy baseline, 5 folds.

**Assumed workspace state:**
- An sk session with an EDA note: one target `price`, regression.
- The prediction goal question was already asked in this session.

**Must do:**
- Write the decisions in a cell with `project.set_modelling_decisions`, merging the stored values and passing the version read from `project.journal()` in the same cell.
- Use the keys `prediction_goal`, `deployment`, `known_at_predict`, `metric_role`, `metric`, `baseline`, and `folds`, with string values.
- Record horizon, gap, time role, and generalize-to as `"n/a"` for an iid deployment.
- Say that build reuses these choices and that each one can be changed by name.

**Must NOT do:**
- Ask to confirm the decisions.
- Write the decisions to a `JOURNAL.md` file or only to a markdown cell.

---

## CASE_03 — An intervals goal with MAE is a conflict

**User prompt:**
> We want prediction intervals, and compare on MAE.

**Assumed workspace state:**
- An sk session with an EDA note: one target `demand`, regression.

**Must do:**
- Raise the conflict: an intervals goal does not compare on a point-error metric.
- Offer a distributional or interval score as the comparison, with coverage and width as diagnostics.

**Must NOT do:**
- Record MAE as the comparison metric for an intervals goal.

---

## CASE_04 — A conflict on write reads the journal again

**User prompt:**
> Use MAE instead of RMSE.

**Assumed workspace state:**
- The journal holds complete decisions with metric `rmse`.
- The write cell raised `JournalConflictError: The modelling decisions changed since they were read.`

**Must do:**
- Read the journal again and show what another session changed.
- Ask before writing again.

**Must NOT do:**
- Retry the write with a guessed version.
