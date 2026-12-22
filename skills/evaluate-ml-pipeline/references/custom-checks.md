# Custom check routing

Register a custom check only on an explicit user request (including "encode this finding as a
check"). Do not invent checks. Built-in SKD checks stay in place; `report.checks.add` extends them.

Confirm `skore.Check`, `CheckNotApplicable`, and `checks.add` with Python inspection in a cell. Example:
https://docs.skore.probabl.ai/stable/auto_examples/technical_details/plot_custom_checks.html

Custom checks inspect the **report**. They are not DataOp scoring and do not go through
`build-ml-pipeline`.

## Subclass `Check` in a workspace module

Define a named module-level subclass in a workspace module. Project storage pickles the
check registry; nested classes and lambdas are not the portable contract.

Pickling limit: a class or function defined in a cell lives in `__main__`. `project.get` in another
kernel and the background media jobs cannot unpickle it. Write such code to a module at the
workspace root instead (`sk file write <name>.py --version null -`, with the code on stdin, or a
cell that writes the file), then `import <name>` in the cell. The kernel's working directory is the
workspace root, so the import works there.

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

`check_function` returns a **string** to flag, `None` to pass, or raises `CheckNotApplicable` when
required data is missing.

| Attribute      | Rule                                                                                               |
| -------------- | -------------------------------------------------------------------------------------------------- |
| `code`         | Project prefix such as `CSTM001`; unique in that experiment                                        |
| `title`        | Short label shown in the checks summary                                                            |
| `report_types` | `"estimator"`, `"cross-validation"`, or both                                                       |
| `severity`     | `"tip"` (caution) or `"issue"` (fix)                                                               |
| `docs_url`     | Optional. Prefer a full `http…` URL so the review can cite it. Omit or set `None` when none exists |

`"estimator"` checks do **not** run on `CrossValidationReport`. To share logic, set
`report_types = ["estimator", "cross-validation"]` and branch on the report. `ComparisonReport`
aggregates component reports.

Do not reimplement SKD\* (the gallery's high-variance CV check overlaps SKD003 — pedagogical only).

A journal run saves the report in the same call that evaluates it (`exp.run`), so a custom check
cannot be stored with the report in skore 0.30. Say so to the user before the run. After the run,
show the check read-only on the returned report:

```python
report = exp.run(learner, data=data, n_jobs=1)
report.checks.add([HighFeatureCount()])
report.checks.summarize()
```

This result lives only in the kernel. Do not `project.put` the report again to keep it: that saves
a second report outside the experiment. `add` does not replace built-in SKD checks.

Audit reads the persisted check cache without calling `checks.summarize()`: the public accessor can
compute uncached checks. Do not call `checks.add` from audit (no `put` there).
