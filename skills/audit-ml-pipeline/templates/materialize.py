"""Read a stored report in one cell; never fit, evaluate, or put.

Supply report_id, not a report key. `project` is already defined in the kernel.
Skore 0.29 has no cached-only public
checks summary: summarize() can run missing checks. Read the stored cache
when available instead; missing entries are not evidence of passed checks.
"""

# ruff: noqa: F821

import json


def _pipe_table(frame):
    """A Markdown pipe table; `DataFrame.to_markdown` needs tabulate, which is not installed."""
    rows = [[str(c) for c in frame.columns]] + [
        [str(v).replace("|", "\\|") for v in row] for row in frame.itertuples(index=False)
    ]
    lines = ["| " + " | ".join(row) + " |" for row in rows]
    return "\n".join([lines[0], "|" + "|".join(" --- " for _ in rows[0]) + "|", *lines[1:]])


report = project.get(report_id)
cached_checks = getattr(report, "_check_results_cache", None)
checks_section = (
    f"```json\n{json.dumps(cached_checks, default=str, indent=2)}\n```"
    if cached_checks
    else "Stored checks unavailable; no checks were run."
)
metrics = report.metrics.summarize().frame(verbose_name=True, flat_index=False)
table = metrics.reset_index()
# MultiIndex labels print as tuples; join their levels into readable headers.
table.columns = [
    " ".join(str(level) for level in column if level not in ("", None))
    if isinstance(column, tuple)
    else column
    for column in table.columns
]
digest = (
    f"# Report audit: {report_id}\n\n"
    f"Report type: {type(report).__name__}\n\n"
    "## Stored checks\n\n"
    f"{checks_section}\n\n"
    "## Metrics summary\n\n"
    f"{_pipe_table(table)}\n"
)
print(digest)
