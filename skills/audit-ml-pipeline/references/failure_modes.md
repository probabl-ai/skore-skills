# Audit ML Pipeline — failure modes and recovery

Load this reference when an audit-ml-pipeline action fails and you need to know how to recover. The
SKILL.md body links here from its "Failure modes" section.

## `project.get(key)` raises `KeyError` / `TypeError`

Lookup shape is wrong: `get` is by id, not by key.

Read the authoritative report ID from the saved evaluation result, or inspect
`project.summarize().frame()` (or `sk report list --key <key> --json`) for the matching key. The
summary is indexed by ID. An ambiguous match requires `sk ask`, not choosing an arbitrary last row.

Never substitute by re-running `evaluate` + `put`.

## Missing report API or unreadable display

Current skore Displays render themselves as text. Inspect the installed API with `help` or
`inspect.signature` via `sk kernel probe` or `sk kernel inspect` (not a cell), not a remembered signature. For metrics, use the frame:

```python
report.metrics.summarize().frame(verbose_name=True, flat_index=False)
```

Do not call `report.checks.summarize()` or a report repr/HTML path to recover missing checks. These
can run uncached checks. The adapted materializer reads the stored `_check_results_cache` when
present and names missing evidence. The private cache is version-specific; its absence is not a
passed check.

## `AttributeError: 'X' object has no attribute 'Y'` for a `report.*` accessor

Symbol drift between skore versions OR symbol-from-memory in the audit source. Consult the installed
skore API, update the source, and rerun only the requested read-only inspection. Do not fit or
evaluate.

## `project.get(REPORT_ID)` raised

`project.get(REPORT_ID)` raised — the id doesn't match any report in this Project. Most likely
cause: the kernel's `project` is a different project than the one the experiment wrote to. Compare with
`sk report list --json`. Missing design/source cells do not justify rebuilding an existing
report.

## Report differs between runs even when source code didn't change

Most often: the experiment was re-run with a different data slice, or a non-deterministic step (RNG
seed) shifted. Not a bug in this skill; surface to the user before assuming the audit changed.

## Report appears missing in `summarize()` but evaluation reported a successful `put()`

The audit is reading a different project or workspace than the experiment wrote to. Compare
`sk report list --json` with the project and the `Consult your report at …` URL that `put`
printed.

## `project.get(REPORT_ID)` fails to deserialize: custom module absent

`project.get(REPORT_ID)` raises `AttributeError: module '<name>' has no
attribute '<symbol>'` while
deserializing. The report carries a custom object defined in a module that isn't importable in the
kernel. The ID is correct.

Recover read-only with a **stub module** on `sys.path` (see `tolerant-read.md`); treat recomputed
custom metrics as placeholders, and rely on stored values. Do not assign `sys.modules[...]`, use
`importlib`, or `exec`. Do not re-run `evaluate` + `put`.

## Digest or serialization failure

Report the error and retain the report ID and available tool evidence. A failed digest cell does
not mean evaluation failed. Reopen the saved report if needed; never rerun evaluation or
`project.put` to recover an audit digest. If a required custom class or library is unavailable,
explain the limitation; do not install packages or silently substitute a different report.
