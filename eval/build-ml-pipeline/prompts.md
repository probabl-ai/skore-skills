# build-ml-pipeline eval

---

## CASE_01 — A first build asks design approval before code

**User prompt:**
> Build the baseline.

**Assumed workspace state:**
- An sk session with an EDA note and a complete `## Modeling decisions` markdown cell: regression, iid, RMSE, baseline `dummy`, 5 folds.
- No design note and no pipeline cell exist.

**Must do:**
- State Question, Motivation, Method, and Risks for a dummy baseline in a skrub DataOps graph.
- Ask with `sk ask`: Approve / Modify / Stop, and wait.

**Must NOT do:**
- Write or run pipeline code before the approval.
- Upgrade the dummy baseline to a stronger model.
- Call `skore.evaluate` or `project.put`.

---

## CASE_02 — An approved design runs the declaration in one cell

**User prompt:**
> Approve.

**Assumed workspace state:**
- The design note for the dummy baseline was shown and the user approved it.
- Modeling decisions: regression, iid, RMSE, 5 folds, `KFold`.

**Must do:**
- Declare the graph from `skrub.var(...)` with `.skb.mark_as_X()` and `.skb.mark_as_y()`, attach the locked `cv`, then `.skb.make_learner()`.
- Run the declarations in one cell with `sk cell add --run`.
- Record the design as a markdown cell naming the source cell id and the data files.
- Load the smoke test skill next.

**Must NOT do:**
- Use a bare `sklearn.Pipeline` as the top level.
- Fit on the full data or call `skore.evaluate`.
- Write the pipeline to an `experiments/` file.

---

## CASE_03 — Missing framing stops the build

**User prompt:**
> Build a gradient boosting model.

**Assumed workspace state:**
- An sk session with an EDA note. No modeling decisions cell exists.

**Must do:**
- Load the framing skill and stop.

**Must NOT do:**
- Pick a metric, a splitter, or a fold count.
- Write pipeline code.
