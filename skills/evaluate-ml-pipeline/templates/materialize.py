"""Evaluation/persistence tail for one approved attempt, run as one cell.

Supply learner, data, report_key, and train_data. `project` is already defined in
the kernel. train_data is None except for a predefined train/test split; then data
contains only test bindings.
"""

# ruff: noqa: F821

import skore

if train_data is None:
    report = skore.evaluate(learner, data=data, n_jobs=1)
else:
    fitted = learner.fit(train_data)
    report = skore.evaluate(fitted, data=data, splitter="prefit", n_jobs=1)

# Add only explicitly requested custom checks here, before summarize and put.
report.checks.summarize()
project.put(report_key, report)
report
