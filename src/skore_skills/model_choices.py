"""Compute the deterministic entry menu for the model workflow."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from skore_skills.design_consent import has_unapproved_design
from skore_skills.frame import _raw_rows, modeling_decisions_state
from skore_skills.journal import _reports_by_canonical_id, _source_label
from skore_skills.project import open_project
from skore_skills.workspace import snapshot

_MODEL_STATUSES = frozenset({"running", "history", "abandoned"})


def _project_facts(
    root: Path,
) -> tuple[set[str], list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    project = open_project(root)
    frame = project.experiments.frame()
    reports = _reports_by_canonical_id(project)
    history_names: set[str] = set()
    backlog: list[dict[str, Any]] = []
    ideas: list[dict[str, Any]] = []
    pending: list[dict[str, Any]] = []
    if frame.empty:
        return history_names, backlog, ideas, pending
    for _, row in frame.iterrows():
        status = str(row["status"])
        name = str(row["name"])
        if status in _MODEL_STATUSES:
            history_names.add(name)
        source = _source_label(
            row["source_id"] if isinstance(row["source_id"], str) else None,
            row["check_code"] if isinstance(row["check_code"], str) else None,
            reports,
        )
        entry = {
            "id": str(row["id"]),
            "name": name,
            "question": str(row["question"]),
            "status": status,
            "source": source,
            "version": int(row["version"]),
        }
        notes = row["notes"] if isinstance(row["notes"], str) else None
        if status in {"backlog", "running"} and has_unapproved_design(notes):
            pending.append(entry)
        if status == "backlog":
            backlog.append(entry)
        elif status == "aside":
            ideas.append(entry)
    return history_names, backlog, ideas, pending


def model_choices(root: Path) -> dict[str, Any]:
    """Return model-entry choices justified by workspace and project evidence."""
    status = snapshot(root)
    if modeling_decisions_state(root) != "locked":
        return {
            "action": "stop",
            "reason": "modeling_decisions_unlocked",
            "modeling_decisions": status["modeling_decisions"],
        }

    history_names, backlog, ideas, pending_design = _project_facts(root)
    experiments = root / "experiments"
    experiment_names = (
        {
            path.stem
            for path in experiments.glob("*.py")
            if path.is_file() and path.stem != "__init__"
        }
        if experiments.is_dir()
        else set()
    )
    model_names = sorted(history_names | experiment_names)

    rows = _raw_rows(root)
    choices: list[dict[str, str]] = []
    if not model_names and not pending_design:
        choices.append(
            {
                "id": "baseline",
                "reason": (
                    f"locked baseline is {rows['baseline']}: {rows['baseline_note']}"
                ),
            }
        )
    if status["data_analysis"] == "present":
        choices.append(
            {
                "id": "eda_proposal",
                "reason": "recorded EDA is available",
            }
        )
    if backlog:
        choices.append(
            {
                "id": "backlog",
                "reason": f"{len(backlog)} backlog item(s) available",
            }
        )
    choices.append(
        {
            "id": "discuss",
            "reason": "discussion is always available",
        }
    )
    return {
        "model_names": model_names,
        "data_analysis": status["data_analysis"],
        "backlog": backlog,
        "ideas": ideas,
        "pending_design": pending_design,
        "choices": choices,
    }


def render_model_choices(root: Path) -> str:
    """Serialize the model-entry choice snapshot as JSON."""
    return json.dumps(model_choices(root), indent=2) + "\n"
