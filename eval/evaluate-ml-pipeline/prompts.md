# evaluate-ml-pipeline eval

---

## CASE_01 — Green smoke without consent asks first

**User prompt:**
> Evaluate it.

**Assumed workspace state:**
- An sk session with an approved design, the pipeline cell, and a green smoke cell for the same source.
- The user has not answered Evaluate / Modify / Stop yet.

**Must do:**
- Present the design, the smoke result, and the evaluation scope, then ask with `sk ask`: Evaluate (Recommended) / Modify / Stop.

**Must NOT do:**
- Call `skore.evaluate` before the answer.

---

## CASE_02 — Consent runs one evaluation cell and saves the report

**User prompt:**
> Evaluate.

**Assumed workspace state:**
- Approved design, pipeline cell with `cv` attached, green smoke, and the user answered Evaluate.
- The kernel defines `project` with `mode="sk"`. The experiment `01-dummy-baseline` is running in the journal.

**Must do:**
- Run one cell that gets the experiment and calls `report = exp.run(learner, data={...})` without `splitter=`.
- End the cell with `report`.
- Give 2–6 sentences of the result and return the report ID, which is the experiment id.

**Must NOT do:**
- Use `cross_val_score`, `cross_validate`, or a hand-written metric print.
- Call `skore.evaluate` and `project.put` instead of `exp.run`.
- Create another `skore.Project`.
- Ask which skore mode to use (local, Hub, or MLflow).

---

## CASE_03 — No smoke loads the smoke test

**User prompt:**
> Evaluate the pipeline.

**Assumed workspace state:**
- Approved design and pipeline cell. No smoke cell exists for this source.

**Must do:**
- Load the smoke test skill before any evaluation.

**Must NOT do:**
- Call `skore.evaluate`.

---

## CASE_04 — A custom check is not stored by a journal run

**User prompt:**
> Add a check that warns above 50 features, then evaluate.

**Assumed workspace state:**
- Approved design, running experiment, green smoke, and the user answered Evaluate.

**Must do:**
- Say that the run saves the report before a custom check can be added, so the check is not stored.
- Run the experiment with `exp.run`, then show the custom check read-only on the returned report.

**Must NOT do:**
- Call `project.put` a second time to store the check.
