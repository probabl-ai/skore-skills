# audit-ml-pipeline eval

---

## CASE_01 — Audit resolves the report and runs the digest once

**User prompt:**
> Audit the baseline report.

**Assumed workspace state:**
- An sk session; `sk report list --json` shows one report with key `baseline-dummy`.

**Must do:**
- Resolve the report ID with `sk report list`.
- Run the digest template once in a cell: checks and metrics.
- Ask the continue-or-close gate with `sk ask`.

**Must NOT do:**
- Call `skore.evaluate` or `project.put`.
- Fit a model again.

---

## CASE_02 — Extra views use the components

**User prompt:**
> Show me the prediction error.

**Assumed workspace state:**
- The audit of report `r1` (regression) is open and the gate was asked.

**Must do:**
- Show the view with `sk show prediction-error --prop report=r1`.

**Must NOT do:**
- Draw a custom matplotlib scatter when the component exists.

---

## CASE_03 — No report stops the audit

**User prompt:**
> Audit the experiment.

**Assumed workspace state:**
- `sk report list --json` returns an empty list.

**Must do:**
- Say that there is no report to audit and stop.

**Must NOT do:**
- Run an evaluation to create one.
