"""Agent-only materialize. Copy to scratch/results/<name>/materialize.py.

Do not commit. This is the only evaluation run; running it again on a
``history`` experiment reloads the stored report. Do not execute
``experiments/<name>.py`` and do not ``notebook convert`` it.
Replace the ``<CALL>`` block with that file's fit / ``experiment.run``
call, same arguments and order, inside the ``else``. Add requested
custom checks in ``<CHECKS>``. Leave the rest.
The tail writes
``report.html``, ``report.txt``, ``checks.html``, ``metrics.html``,
``id.txt``, and the Method graph (``pipeline.svg``) and DataOp report
(``pipeline/``). The agent writes ``locator.txt`` from ``id.txt``.
"""

from html import escape

from <pkg> import PROJECT_ROOT
from skore_skills.project import find_experiment, open_project

NAME = "<name>"

project = open_project(PROJECT_ROOT)
experiment = find_experiment(project, NAME)
assert experiment is not None, f"experiment {NAME!r} not found in project"

if experiment.status == "history":
    stored = project.summarize().frame()
    ids = stored.index.get_level_values("id")[stored["report_id"] == experiment.id]
    report = project.get(ids[-1])
else:
    # <CALL>
    report = experiment.run(...)
    # </CALL>

# <CHECKS>
# Custom checks from src/<pkg>/checks.py: import and report.checks.add([...]).
# </CHECKS>

results = PROJECT_ROOT / "scratch" / "results" / NAME
results.mkdir(parents=True, exist_ok=True)
try:
    checks_html = report.checks.summarize()._repr_html_()
except ImportError as exc:
    checks_html = f"<p>Checks unavailable: {escape(str(exc))}</p>"
metrics = report.metrics.summarize().frame(verbose_name=True, flat_index=False)
(results / "report.html").write_text(report._repr_html_(), encoding="utf-8")
(results / "report.txt").write_text(repr(report) + "\n", encoding="utf-8")
(results / "checks.html").write_text(checks_html, encoding="utf-8")
(results / "metrics.html").write_text(metrics._repr_html_(), encoding="utf-8")
summary = project.summarize().frame()
report_id = summary.index.get_level_values("id")[summary["key"] == NAME][-1]
(results / "id.txt").write_text(f"{report_id}\n", encoding="utf-8")

learner = (
    report.estimator_
    if hasattr(report, "estimator_")
    else report.reports_[0].estimator_
)
data_op = learner.data_op.skb
(results / "pipeline.svg").write_bytes(data_op.draw_graph().svg)
data_op.report(
    eval=False,
    open=False,
    overwrite=True,
    output_dir=results / "pipeline",
)
