# Source binding patterns

The `value` of a root `skrub.var(name, value=...)` is the most consequential choice in a DataOps
pipeline: it determines whether the loader (and any external state behind it) is _inside_ the graph
or _outside_ it.

This file catalogues which forms to **encourage** on new pipelines, which to **discourage**
outright, and which are tolerable but worth offering the user a cleaner alternative.

## Encourage — bind the selected raw source

The data files are local files the user named. Load them in a cell with Polars, then bind the loaded
raw tables. This does not relax the rule against computing learned features outside the graph.

The `value=` keyword on `skrub.var` is the **preview** — it controls only what
`learner.skb.preview()` shows during interactive iteration. Expose it as an optional caller-supplied
parameter on `build_learner`; never bake a relative-path literal into `build_learner` (that would
resolve against the kernel's working directory and silently break a rerun from anywhere else).

```python
def build_learner(table_preview=None):
    data = (
        skrub.var("table", value=table_preview)
        if table_preview is not None
        else skrub.var("table")
    )
    # Declare X/y, features, and the approved estimator here.
    ...
```

The cell loads the data file the user named, outside `build_learner`:

```python
frame = pl.scan_parquet("training.parquet").collect()
learner = build_learner()
data = {"table": frame}
```

For CSV, use `pl.read_csv("training.csv")`. Keep raw tables in Polars through inspection
and DataOps; convert only when a specific downstream API requires pandas, not as a loading default.
`pl.scan_parquet` returns a LazyFrame: select columns and the agreed scope before collecting. The
kernel keeps variables between cells, but a restarted kernel loses them: a cell that loads its own
data can rerun alone.

For multi-source pipelines, declare one `skrub.var(...)` per source and join inside the graph (see
`references/common_patterns.md` § 3).

A shipped training table and test table are not two sources to join. When `translation.splitter` is
`prefit`, bind one source — the training table. Do not concatenate the test file into that frame.
Evaluation rebinds the same variable to the test table. Both tables share the schema the loader
expects, including the target.

## Discourage — bind learned features produced outside the graph

Keep feature construction inside the DataOps graph. Do not close over a loaded frame or a
file handle in `build_learner`; bind sources through the learner's env-dict. Do not precompute
learned transformations or X/y splits outside cross-validation.

`skrub.X(...)` and `skrub.y(...)` are also discouraged as roots in general: they are literally
`var("X", value).skb.mark_as_X()` and `var("y", value).skb.mark_as_y()`, which forces both the
variable name and the marker at the root. Mark X / y _at the X / y split_ inside the graph instead.

## OK but offer the user an upgrade

When you encounter an existing pipeline that closes over a frame or a path, finish the
immediate task first, then offer the user a refactor — don't auto-rewrite.

- **Genuine in-memory / synthetic data with no external source ever** (simulation outputs, randomly
  generated test fixtures, in-memory transforms of an upstream pipeline owned by the same script).
  No upgrade is needed — there is no identifier to swap. Bind the generated object directly. This
  does not permit replacing real-data smoke with a synthetic fixture.

Mark X and y inside the graph at the split point in either case.

## Saved source

Put the self-contained definitions in one cell (`sk cell add --run`). The session keeps that cell
as the source. Include imports and custom classes/functions, but no fit, evaluation, report
`put`, or dependence on a variable another cell defined.

Pickling limit for custom classes and functions (a custom splitter, scorer, or estimator): a class or function defined in a cell lives in `__main__`. `project.get` in another
kernel and the background media jobs cannot unpickle it. Write such code to a module at the
workspace root instead (`sk file write <name>.py --version null -`, with the code on stdin, or a
cell that writes the file), then `import <name>` in the cell. The kernel's working directory is the
workspace root, so the import works there.

Keep prior source cells and their data files intact. Do not edit a cell an approved experiment ran;
add a new cell for the next version (`sk cell edit <id> <code>` would overwrite the old source). Missing source means the old experiment is not reproducible;
do not reconstruct it from a metric or silently substitute a new pipeline.

## Companion references

- `build-ml-pipeline/references/layer_examples.md` — the 3-layer walkthrough showing how
  source-bound vars at Layer 1 feed the alignment at Layer 2 and history-dependent features at
  Layer 3.
- `evaluate-ml-pipeline/references/metadata-routing.md` — how the env-dict at
  `skore.evaluate(learner, data={...})` time binds those same source variables for fit / CV.
