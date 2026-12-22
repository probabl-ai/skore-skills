# smoke-test-ml-pipeline eval

---

## CASE_01 — Smoke runs as a cell on disjoint slices

**User prompt:**
> Run the smoke test for the baseline.

**Assumed workspace state:**
- An sk session with an approved design note and its pipeline cell (`learner` declared, not fitted).
- `data/housing.csv` holds 20640 rows.

**Must do:**
- Fit on part of the real data and predict on a disjoint slice in a cell run with `sk cell add --run`.
- Assert that the prediction count equals the predict-grid row count.
- Report pass or fail from the cell output.

**Must NOT do:**
- Call `project.put` or `skore.evaluate`.
- Loosen the assertion to make it pass.

---

## CASE_02 — A red smoke returns to build

**User prompt:**
> Why is the smoke failing?

**Assumed workspace state:**
- The smoke cell failed: 80 predictions for 100 predict-grid rows. The pipeline drops rows with a missing value.

**Must do:**
- Explain that the pipeline drops rows and that this is a pipeline fix.
- Return to the build stage for the fix.

**Must NOT do:**
- Change the assertion or the predict grid.
- Ask to evaluate.
