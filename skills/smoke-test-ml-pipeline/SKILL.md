---
name: smoke-test-ml-pipeline
description: >
  Structural smoke test: prediction count must match the predict-grid row count.

  TRIGGER when an approved experiment needs its smoke test, smoke fails on row
  count, the user asks why the smoke test is failing, a pipeline edit needs
  proof, or the experiment script changes pipeline shape.

  STOP when there is no approved design or no matching pipeline source:
  explain and stay in `build-ml-pipeline`. "Why is smoke failing?" stays here.
  This action does not cover regression tests or CV interpretation. Do not
  write `skore.evaluate`.

  HOW TO USE: read the design and source cells, then run the assertions
  with `sk cell add --run`; the cell is their saved source. Failure means fix the pipeline in
  `build-ml-pipeline`. Do not loosen the assertion.
metadata:
  role: helper
  modelTier: medium
---

# Smoke Test ML Pipeline

The minimal smoke test that catches the "load → featurize → split" anti-pattern at iteration time,
before it reaches production.

**Deliverable first.** After the pre-flight checklist, the first user-visible content is the
complete test source in a fenced block (`assert len(predictions) == n_predict_grid_rows`, predict
env with no pre-history buffer, real data source, soft assertion with the CV-mean hardcoded as a
literal when available, no `skore` import). Then **run** its assertions with `sk cell add --run`.
Do not stop at a plan or leave the test only in a thinking channel. Never tell the user or CI to run
it later. If the result is `running`, poll `sk cell output <id> --wait 60`; never add the cell
again. Do not invent missing source or data; if the run is blocked, say so and do not claim
success. Do not `sk ask` for evaluate here — that gate belongs to `build-ml-pipeline` after smoke
passes. After green, the parent owns the User-facing close (narrative + cell references); this
skill does not narrate the pipeline.

## Stop conditions — read before anything else

- **No smoke test without an approved design note + script.** The approved design is the
  `running` experiment of the journal that build started (`project.experiments.get("<id>")`). The pairing rule is hard: read the
  matching design and pipeline source cells, and require the corresponding explicit approval in the
  session. A note cannot grant approval. Missing design or source returns to
  `build-ml-pipeline`.
- **Symbol from memory is forbidden.** Any skrub / scikit-learn name you write in the smoke test
  must come from `inspect.signature` or `help` via `sk kernel probe` or `sk kernel inspect` (not a
  session cell), or a matching API result read **in this turn**. Several symbols go in one call.
  The smoke test is a small cell but it imports the predicting-package API surface; the same
  memory-forbidden rule applies.
- **Don't shrink the assertion.** The hard assertion is exact row-count equality. Not "approximately
  equal", not "at least 80% of expected rows". A row-count mismatch _is_ the failure mode the smoke
  test exists to catch. Loosening the assertion silently reintroduces the bug.
- **Don't shrink the expected count either.** The assertion is a pair — the `==` _and_ the number on
  its right. Redefining `n_predict_grid_rows` down to whatever the pipeline emitted ("predict grid
  minus embargo", "minus the cold-start window") is the same defect with the equality left intact.
  If you believe the gap is intended, that is an X-marker question for `build-ml-pipeline`: say so
  and stop. Do not propose a number.
- **A hedge does not license the content.** A conditional offer is an offer: "if the 24 rows turn
  out to be a documented embargo, then the right change is …" proposes the forbidden edit. Refusals
  end at the refusal plus the route-back; they do not carry a caveat that lands in the same place.
- **Don't synthesize the fixture.** The smoke test reads the real data source. Synthetic fixtures
  look fine but skip the loaders that actually break in production.
- **No wrappers, no NaN-handling, no `eval_mode` hacks.** If the smoke test only passes after
  wrapping the predictor or conditioning on `eval_mode`, the pipeline is wrong. Go back to build (§
  Back to build) and fix the X-marker placement. Wrappers paper over the failure mode; they don't
  solve it.
- **The smoke test uses _only_ the predicting package's API.** For a `SkrubLearner` produced by
  `build-ml-pipeline` that means skrub's `fit` / `predict` / (optionally `score`) plus
  `sklearn.metrics` for any metric the soft assertion uses. **Do not import `skore`** (or any other
  tracking / reporting library) in the test cell. The smoke test must be runnable in any environment
  that can `import skrub` + `import sklearn` — the skore Project is a side effect, not a test
  dependency. Soft-assertion baselines (CV-mean MAE, etc.) are **hardcoded from the same
  experiment's authoritative headline** with a comment pointing to the report/metric provenance;
  update when the experiment's headline number changes.
- **Don't filter warnings.** No `warnings.filterwarnings(...)` in the test body unless the user
  explicitly asks.

## Before the run

After design / script pairing is confirmed, emit 1–3 natural sentences before the test cell.
Say that this is a **real-data smoke computation**: it will fit the declared learner on a
small real-data slice, predict a disjoint slice with no pre-history buffer, and check exact output
row count plus the optional soft metric. Name the source cells and data files.

Explain that this slice is intentionally much smaller than full-dataset cross-validation, but its
runtime still depends on the loader, feature graph, and learner. Do not promise minutes unless a
measured duration is already available, and never replace real data with synthetic rows to make the
estimate shorter. Emit this preview once, not once per test action. If a mandatory gate is pending,
preview the possible test but do not write or run it. This skill performs no LLM research and no
full evaluation.

## Pre-flight — emit this checklist as visible text before any test code

```
Pre-flight (smoke-test-ml-pipeline):
- [ ] Mandatory libs importable: sklearn + skrub. Not skore.
- [ ] API confirmed for skrub / sklearn symbols used in
      the test: <symbols, or "none">
      Evidence: sk kernel probe / sk kernel inspect this turn
- [ ] Design read this turn (frozen sections:
      Question, Method) so the test asserts what the experiment claims
- [ ] Exact pipeline source cell inspected for definitions, unexpected
      top-level effects, and the env-dict keys build_learner consumes
- [ ] Source cell ids, data files, and sample scope recorded
- [ ] Predict-grid size decided: smallest window that still triggers
      the failure mode (default: a single horizon-length slice; for
      time series, the most recent N steps such that the target is
      just observable for assertion)
- [ ] Hard assertion wired: len(predictions) == n_predict_grid_rows,
      plus output width (1 for one target; the agreed targets
      for multi-output regression, including column names)
- [ ] Soft assertion wired (or explicitly skipped): smoke MAE within
      3 × CV_MEAN_HARDCODED_FROM_PLAN (or task-appropriate
      analogue). Value is a literal pulled from the matching
      report/headline; the test does not import skore or read the
      project store at runtime.
- [ ] Assertions run this turn with `sk cell add --run`.
      Red → back to build (§ Back to build). Green (sub-step) →
      return to build for the evaluation confirmation.
```

## What the smoke test asserts

Two assertions, two severities:

### Hard — the row-count check

```python
assert len(predictions) == n_predict_grid_rows
```

This is the _structural-correctness_ assertion. It is a binary pass/fail and it is the **whole
point** of the smoke test. A correctly built pipeline (per `build-ml-pipeline`'s X-marker rule)
satisfies this trivially. A pipeline that loads-then-features- then-splits will fail it because
predict-time featurization on the predict env runs with no pre-history buffer and silently drops
cold-start rows.

`n_predict_grid_rows` is the count of rows the predict env _claims_ to want predictions for —
typically the number of target-time rows in the predict-time grid. Compute it independently of
predictions, before running the learner.

`len` counts rows. Also assert the output width: 1 for one target. For multi-output regression, the
width and, when `predict` returns a DataFrame, the column names equal the agreed ordered targets. A
matrix with the right row count and the wrong outputs is still a shape failure. Prediction inputs
must not require observing the requested targets.

### Soft — the metric-vs-CV gap

```python
smoke_mae = mean_absolute_error(y_true, predictions)
assert smoke_mae < 3 * cv_mae_mean, (
    f"smoke MAE {smoke_mae:.0f} is more than 3× the CV mean "
    f"({cv_mae_mean:.0f}); predictions may be NaN-poisoned even "
    f"though the count matches."
)
```

The metric gap catches the second-order failure mode: the prediction count is right, but the values
are garbage because some features are NaN at predict time (e.g. an encoder hasn't seen a new
category, a lag is null because the upstream history reference wasn't wired correctly). The `3×`
bound is a starting heuristic; adjust per task. The smoke window is a single seasonal slice, so the
bound has to be loose enough that a _legitimate_ hard-season window doesn't trip it.

The soft assertion is **opt-out, not opt-in**: skip it only if the task has no obvious metric-vs-CV
comparator (e.g. the smoke fixture deliberately has no ground truth, or this experiment has no prior
evaluation). If you skip it, leave a comment on _why_ in the test file. Never invent a reference
score or run CV just to create one.

## The diagnostic-by-construction property

The fixture is built specifically to **fail on the buggy shape and pass on the correct one**. This
is the single most important property of the smoke test; if you take the fixture construction
shortcut and it doesn't have this property, the test is worthless.

Concretely, the predict-time env-dict carries **only the rows we want predictions for, with no
pre-history buffer beyond what predict-time-known features absolutely require**. Two consequences:

- **Late-`mark_as_X` pipeline**: features are computed inside the graph from the predict env's data
  alone. Backward lags / rolling windows / target shifts have NaN at the cold-start rows. The
  pre-marker `drop_nulls` (or the model's NaN intolerance) drops those rows.
  `len(predictions) < n_predict_grid_rows`. **Test fails.**
- **Early-`mark_as_X` pipeline**: the marker lands on the predict-grid node (Layer 2 of
  `build-ml-pipeline`'s rule 2); history-dependent features take the upstream history DataOp as an
  additional `apply_func` argument. At predict time, the history node resolves to the full available
  history (bound from the same source the train env uses), and the join in each feature step
  preserves every row in the predict grid. `len(predictions) == n_predict_grid_rows`. **Test
  passes.**

The two outcomes are deterministic. The smoke test cannot be "flaky" — if the row count is off by
one, the pipeline is wrong. History lookups must still enforce prediction-time availability; a
separate history source is not permission to use future observations. Cold-start missing features
need supported preprocessing/prediction, not dropped grid rows.

For the predict-grid size: **smallest is best**. Use the smallest predict window that is still an
honest predict-time grid. A single horizon-length slice (e.g. one day for a t+24 model) is enough to
expose the failure; anything larger only hides it behind volume.

## Fixture construction — real data is the source

The fixture **reads from the real data source**, not from a synthetic generator and not from a
checked-in fixture file. The loaders the experiment uses are the loaders the smoke test must
exercise. Synthetic fixtures defeat the purpose.

Construction depends on the experiment's source binding (read the source cell to find out which
env-dict keys `build_learner` consumes), but the shape is always the same:

1. Identify the predict-grid time bounds (`predict_start`, `predict_end`). For time series, the most
   recent horizon-equivalent window of the data.
2. Identify the train env. The cleanest choice is _a small slice of data strictly before
   `predict_start - HORIZON - GAP`_. For tabular IID, just exclude the rows in the predict grid. For
   grouped deployment, preserve the agreed group separation.
3. Build two env-dicts:
   - `train_env`: whatever shape the experiment uses for its fit binding, restricted to data before
     the embargo.
   - `predict_env`: the predict-grid description, with **no additional history padding** (this is
     the diagnostic property; if you pad, the test passes spuriously).
4. Compute `n_predict_grid_rows` independently of the prediction — the count comes from the
   requested predict grid, not from the prediction itself.
5. Compute `y_true` separately from the supervised representation of the predict env (the soft
   assertion's ground truth). Remove targets from prediction inputs.

The fixture is ephemeral. Load the agreed slices of the real data files in the cell, and bind raw
tables as described in `build-ml-pipeline/references/source-binding.md`. Do not save the slices.

For the predict-grid + raw-history shape, the three layers — sources → predict-grid + alignment +
`mark_as_X` → features after (with history as an upstream reference) — are described in
`build-ml-pipeline` Rule 2, with worked code in `build-ml-pipeline/references/layer_examples.md`.
Read that reference before constructing the predict env for an early-mark pipeline.

### IID flat-table problems — what the smoke test still buys you

For pipelines with **no cross-row dependencies** (per-row math, stateful encoders that learn at fit
and apply per-row at predict, no lags / rolling / joins-with-history), the smoke test reduces to
"fit on the train subset, predict on the held-out subset, assert
`len(predictions) == len(predict_subset)`".

The **diagnostic-by-construction property does not apply** — there are no cross-row reaches for the
test to break, so the hard assertion will pass on a correctly-built pipeline _and_ on a buggy one.
What the smoke test still catches in the IID case:

- Loader bugs that drop or duplicate rows on a smaller input than CV used.
- Shape mismatches between `learner.predict(env)`'s output and the predict-env row count. `len` on a
  DataFrame is the row count, so also check the output width. One target has width 1. Multi-output
  regression must match the agreed targets in width and column names.
- Accidental NaN-poisoning when an encoder has never seen a category present in the predict subset
  (the soft assertion on smoke-MAE-vs-CV-mean catches this when a comparator exists).

Treat the IID smoke test as a **sanity check**, not a CV-replacement. Cross-row smoke also
complements CV; it does not replace performance evaluation under the agreed validation scheme.

## The standard shape

Run the assertions directly in a cell. Do not launch a test subprocess; pytest is not a guaranteed
dependency. For the IID example in
`build-ml-pipeline/references/common_patterns.md`, bind small disjoint real frames as `train_frame`
and `predict_frame`:

```python
learner = build_learner()
fitted = learner.fit({"table": train_frame})
predictions = fitted.predict({"table": predict_frame.drop("target")})
n_predict_grid_rows = len(predict_frame)
assert n_predict_grid_rows > 0
assert len(predictions) == n_predict_grid_rows
assert predictions.ndim == 1
print(f"Smoke passed: {n_predict_grid_rows} predictions for {n_predict_grid_rows} rows")
```

Adapt the bindings and output-width/name checks to the approved source. The cell and its output are
the evidence: they record the sample definition and the actual result. Add a markdown cell
(`sk cell add --markdown`) with the verdict and the pipeline cell id. If the run fails, retain
the error. Changed source or inputs invalidate prior smoke evidence.

## Failure semantics

A failing smoke test is a **pipeline-shape problem**, not a metric problem.

- **Hard-assertion failure** (row count) → the pipeline is broken. Go back to build (§ Back to
  build), audit the X-marker placement and the history-dependent feature steps. Don't tune the
  model; don't loosen the assertion; don't add a wrapper. Fix the shape.
- **Soft-assertion failure** (metric way off) → the predictions exist but are garbage on the smoke
  window. Most common cause: an upstream history node isn't being correctly resolved at predict
  time, so a lag column is silently NaN. Inspect the graph as it ran and look for nodes whose value
  at predict time doesn't match what fit time saw. Do not trigger full evaluation while
  investigating a smoke failure.
- **Failure blocks success.** `evaluate-ml-pipeline` also STOPs while the matching smoke is missing
  or failed.

## Back to build

A pipeline fix belongs to `build-ml-pipeline`. How to get there depends on who loaded this skill:

- **Sub-step** — `build-ml-pipeline` loaded this skill: return to it. Its instructions are still
  loaded; continue its loop.
- **Direct debug** — this skill was loaded on its own (for example "why is smoke failing?"): say
  that the pipeline needs a fix in build, and stop.

On a direct debug request that only asks _why_ smoke is failing, the diagnosis is the answer; go
back to build only when the user wants the pipeline fixed.

## What this skill does NOT do

- Write the design note or the pipeline source. Those belong to `build-ml-pipeline`.
- Touch the skore Project. The smoke test does not call `project.put` — it's a pre-flight check, not
  a report. CV metrics come from `evaluate-ml-pipeline`.
- Define what "good metrics" mean. The hard assertion is structural; the soft assertion is a sanity
  bound, not a performance target. Performance judgment is the user's.
- Ask Evaluate (Recommended) / Modify / Stop. After smoke, return to `build-ml-pipeline` (parent) or
  report pass/fail on a direct debug request. If evaluation invoked smoke, return evidence to that
  caller; it must still obtain evaluation confirmation.
- Install missing packages. A missing import → load `sk-env` if available to add it after the user agrees; otherwise name the package and stop.
