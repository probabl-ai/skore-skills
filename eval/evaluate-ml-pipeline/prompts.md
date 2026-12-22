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
- The kernel defines `project` with `mode="sk"`.

**Must do:**
- Run one cell that calls `skore.evaluate(learner, data={...})` without `splitter=`.
- Save it with `project.put("<key>", report)` and end the cell with `report`.
- Give 2–6 sentences of the result and return the report ID.

**Must NOT do:**
- Use `cross_val_score`, `cross_validate`, or a hand-written metric print.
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
