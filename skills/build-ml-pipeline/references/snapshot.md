# Unfitted snapshot

After `build_learner` exists and before `smoke run`. No fit, no
`.skb.eval`. Do not call `.skb.full_report`. Do not call `.skb.report`
without `eval=False`.

A `SkrubLearner` wraps its DataOp in `learner.data_op`. The
experiment cell builds the unfitted `build_learner()` and writes
two files from `learner.data_op.skb`. No `environment`.
`results` is `scratch/results/<name>`.

```python
data_op = learner.data_op.skb
(results / "pipeline.svg").write_bytes(data_op.draw_graph().svg)
data_op.report(
    eval=False,
    open=False,
    overwrite=True,
    output_dir=results / "pipeline",
)
```

`pipeline.svg` is the graph the site shows on the page.
`pipeline/index.html` is the DataOp report the page links to. Its
node pages carry each step's source and docstring. Leave `learner`
as the last expression. Confirm `DataOp.skb.report` and
`DataOp.skb.draw_graph` with `python -m skore_skills api get`.

Graphviz is required for both calls. If `dot` is null, or output
contains `install Pydot and Graphviz` or `Format: "svg" not
recognized`, load `add-python-package` for `skrub` once. That load
is what installs or verifies Graphviz (`env graphviz --execute`).
Then run the failed call once more. Do not call `env graphviz` from
this skill. Do not run `dot -c` or `pip install graphviz`. If
that skill is missing, or the retry still fails, name the error in
one line. Do not rewrite the pipeline.

Ensure the experiment's notes Method section contains
`<!-- results-embed: pipeline -->` (update via
`experiment notes --name <name> --version <V>` if absent). Add or
update `experiments/<name>.py`: markdown plus a code cell that builds
the unfitted `build_learner()`, writes `pipeline.svg` and the report
directory, and leaves `learner` as the last expression. Do not add
`experiment.run` or `skore.evaluate` here.
Do not `notebook convert` this unfitted snapshot if the
experiment file already contains `experiment.run` or `skore.evaluate`.
That ban is only for this snapshot, before evaluation.
`model-ml-pipeline` and `evaluate-ml-pipeline` still fill
`experiments/<name>.py` at close, without executing it.

For a pre-evaluation experiment (the source contains no
`experiment.run` / `skore.evaluate`), read the notebook policy
before executing these cells. When `policy.notebooks` is `true`,
`notebook convert experiments/<name>.py` is the one snapshot
execution; add `--html` only when `policy.site` is also `true`.
Do not separately execute the script. When notebooks is `null`
or `false`, do not change policy and use the existing
non-notebook execution. If an existing source already contains
evaluation, keep the unfitted snapshot path above and do not
convert it here; evaluation runs `materialize.py` once
and fills the notebook without a kernel.

If `policy.site` is true and `export-ml-site` is installed, run
`python -m skore_skills site build --if-stale` after this snapshot and
before `smoke run` and the Evaluate question. Skipped or missing
EDA does not defer it. Skip in one line otherwise. If `site
build` errors with `mkdocs-material is required`, load
`add-python-package` for `mkdocs-material` (agent) and build
once more. Do not `pixi add` / `uv add`. If that skill is
missing, or the retry still fails, name the error in one line.
Name a build error; do not skip Evaluate.
