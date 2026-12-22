# Custom check routing

Register a custom check only on an explicit user request (including
"encode this finding as a check"). Do not invent checks. Built-in
SKD checks stay in place; `report.checks.add` extends them.

Confirm `skore.Check`, `CheckNotApplicable`, and `checks.add` with
`python -m skore_skills api get`. Example:
https://docs.skore.probabl.ai/stable/auto_examples/technical_details/plot_custom_checks.html

Custom checks inspect the **report**. They are not DataOp scoring
and do not go through `build-ml-pipeline`.

## Subclass `Check` for report inspection

Define a named module-level subclass in `src/<pkg>/checks.py`, so the
experiment, evaluation, and audit files can all import it. Nested
classes and lambdas are not portable.

```python
from skore import Check, CheckNotApplicable


class HighFeatureCount(Check):
    code = "CSTM001"
    title = "High feature count"
    report_types = ["estimator"]
    severity = "tip"
    docs_url = (
        "https://scikit-learn.org/stable/modules/"
        "feature_selection.html#feature-selection"
    )

    def check_function(self, report):
        if report.X_test is None:
            raise CheckNotApplicable()

        n_features = report.X_test.shape[1]
        if n_features > 50:
            return (
                f"The dataset has {n_features} features which may "
                "hurt model performance. Consider feature selection "
                "or dimensionality reduction."
            )
        return None
```

`check_function` returns a **string** to flag, `None` to pass, or
raises `CheckNotApplicable` when required data is missing.

| Attribute | Rule |
|---|---|
| `code` | Project prefix such as `CSTM001`; unique in that experiment |
| `title` | Short label shown in the checks summary |
| `report_types` | `"estimator"`, `"cross-validation"`, or both |
| `severity` | `"tip"` (caution) or `"issue"` (fix) |
| `docs_url` | Optional. Prefer a full `http…` URL so the review can cite it. Omit or set `None` when none exists |

`"estimator"` checks do **not** run on `CrossValidationReport`.
To share logic, set `report_types = ["estimator", "cross-validation"]`
and branch on the report. `ComparisonReport` aggregates component
reports.

Do not reimplement SKD\* (the gallery's high-variance CV check
overlaps SKD003 — pedagogical only).

## Add it again after every load

The stored report does not keep custom checks: one returned by
`project.get` only runs the built-in checks. Add the check to the
report object each time, before `report.checks.summarize()`:

```python
from <pkg>.checks import HighFeatureCount

report.checks.add([HighFeatureCount()])
checks = report.checks.summarize()
```

Put these lines in:

- `experiments/<name>.py`, after `experiment.run(...)`;
- the `<CHECKS>` block of `scratch/results/<name>/materialize.py`, which
  runs on the first evaluation and on later reloads;
- the `<CHECKS>` block of `scratch/audit/<name>/materialize.py`, and
  `audit/<name>.py` after `project.get`.

`add` does not replace built-in SKD checks. Do not pass `fast_mode`
or `ignore`.
