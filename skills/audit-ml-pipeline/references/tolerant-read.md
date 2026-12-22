# Tolerant read: a report that references custom code not present in the kernel

Load this when `project.get(REPORT_ID)` fails while deserializing a report that was built with a
**custom object** (a splitter, metric, or estimator wrapper) defined in a module that is not
importable here — e.g. it was authored in another environment, or in a cell of another kernel.

The failure looks like one of:

```pytb
AttributeError: module 'workshop_customs' has no attribute 'DateTimeSplit'
AttributeError: Can't get attribute 'DateTimeSplit' on <module '__main__'>
```

The second means the code was defined in a cell of another kernel: objects defined in a cell live in
`__main__`, which a different kernel (or a background media job) cannot unpickle. Use the second recipe
below. Reports built from now on avoid it: custom code lives in a workspace module
(`build-ml-pipeline/references/source-binding.md`).

The report ID is correct; this is a _read limitation_, not a missing report. skore persists custom
objects **by import-path reference**, so the loader must be able to import the module that defines
them.

## Do not rebuild the module at runtime

Do not assign `sys.modules[...]`, use `importlib` / `exec`, or touch `__dict__` / `__class__` on
loaded objects. Read-only means the loaded report stays as stored.

## The path for a named module: a stub module on `sys.path`

Give the import system a **stub** module (placeholder names) and let skore deserialize normally.
Plain file writes, `sys.path.insert`, and a normal `import` are enough:

```python
import os
import sys
import tempfile

scratch = tempfile.mkdtemp()
stub = (
    "def _stub(name):\n"
    "    class Dummy:\n"
    "        def __init__(self, *a, **k): pass\n"
    "        def __call__(self, *a, **k): return None\n"
    "        def __repr__(self): return f'<stub {name}>'\n"
    "    Dummy.__name__ = Dummy.__qualname__ = name\n"
    "    return Dummy\n"
    "def __getattr__(name):\n"
    "    if name.startswith('__'): raise AttributeError(name)\n"
    "    print('STUB resolves', name)\n"
    "    return _stub(name)\n"
)
# Name the stub file after the module in the AttributeError (here
# ``workshop_customs``); the loader imports it under that exact name.
with open(os.path.join(scratch, "workshop_customs.py"), "w") as f:
    f.write(stub)
sys.path.insert(0, scratch)
import workshop_customs  # noqa: E402

report = project.get(REPORT_ID)
```

The module's `__getattr__` resolves each referenced symbol (printing it, which names the custom
splitter / metric) and returns a permissive placeholder that joblib can instantiate. You may then
read the report's **stored** structure, stored checks, and persisted values.

## The path for `__main__`: placeholder attributes

A stub file cannot stand in for `__main__`. Set a placeholder on the running `__main__` for each
name the loader asks for, and retry:

```python
import re
import __main__


def _stub(name):
    class Dummy:
        def __init__(self, *a, **k): pass
        def __call__(self, *a, **k): return None
        def __repr__(self): return f"<stub {name}>"
    Dummy.__name__ = Dummy.__qualname__ = name
    return Dummy


while True:
    try:
        report = project.get(REPORT_ID)
        break
    except AttributeError as error:
        found = re.search(r"Can't get attribute '(\w+)' on <module '__main__'", str(error))
        if not found:
            raise
        print("STUB resolves", found[1])
        setattr(__main__, found[1], _stub(found[1]))
```

Same rule as above: the placeholders name the custom symbols, and only stored values are real.

## Critical: stubbed custom metrics are placeholders, not real

A stub's `__call__` returns `None`. Any custom metric that must be **recomputed** by `summarize()`
therefore yields a meaningless value. Only trust numbers that were **persisted with the report**
(stored/cached values). If a custom metric has to be materialized here rather than read from
storage:

- do NOT present the recomputed value as the real metric;
- label it _"placeholder — not reproducible without the real module"_.

Name the custom symbols you resolved (from the stub log) so the user knows what the report carries,
but be explicit that their computed values are unavailable here. If faithful
custom-metric values are needed, ask the user (`sk ask`) for the module source or for
a self-contained report whose custom objects were serialized by value.
