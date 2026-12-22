"""Decide whether evaluation consent is required before ``experiment.run``."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from skore_skills.gate_context import design_context
from skore_skills.project import find_experiment, require_project

_ASK_CHOICES = ["evaluate", "modify", "stop"]


def evaluate_consent(root: Path, name: str) -> dict[str, Any]:
    """Return the pre-evaluation gate for experiment ``name``.

    Checks smoke test pairing and experiment status/notes from the project.
    A finished ``history`` report cannot be re-run in place (a new run needs
    a new experiment); its notes remain editable for record-outcome.
    """
    cleaned = name.strip()
    if not cleaned:
        raise ValueError("name is required")

    smoke = root / "tests" / "smoke" / f"test_{cleaned}.py"
    if not smoke.is_file():
        return {"name": cleaned, "action": "stop", "reason": "smoke_missing"}

    project = require_project(root)
    exp = find_experiment(project, cleaned)
    if exp is None or not exp.notes or not exp.notes.strip():
        return {"name": cleaned, "action": "stop", "reason": "missing_design"}

    if exp.status == "history":
        return {"name": cleaned, "action": "stop", "reason": "already_evaluated"}
    if exp.status in {"aside", "abandoned", "discarded"}:
        return {"name": cleaned, "action": "stop", "reason": exp.status}

    note = design_context(root, cleaned, notes=exp.notes)
    return {
        "name": cleaned,
        "action": "ask",
        "reason": "first_eval",
        "version": exp.version,
        "choices": list(_ASK_CHOICES),
        "context": {
            "name": cleaned,
            "question": note["question"] or exp.question,
            "experiment": f"experiments/{cleaned}.py",
            "smoke": f"tests/smoke/test_{cleaned}.py",
            "status": exp.status,
        },
    }


def render_evaluate_consent(root: Path, name: str) -> str:
    """Serialize the evaluate-consent gate as JSON."""
    return json.dumps(evaluate_consent(root, name), indent=2) + "\n"
