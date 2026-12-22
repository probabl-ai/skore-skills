"""Evaluation tail for one approved attempt, run as one cell.

Supply exp (the running experiment of the journal), learner, data, and train_data.
`project` is already defined in the kernel. train_data is None except for a
predefined train/test split; then data contains only the test bindings.
`exp.run` evaluates, stores the report under `exp.name` with the experiment id,
and moves the experiment to the history. It is the only evaluation and the only
save of this attempt.
"""

# ruff: noqa: F821

if train_data is None:
    report = exp.run(learner, data=data, n_jobs=1)
else:
    fitted = learner.fit(train_data)
    report = exp.run(fitted, data=data, splitter="prefit", n_jobs=1)

report
