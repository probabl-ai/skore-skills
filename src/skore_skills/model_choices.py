"""Compute the deterministic entry menu for the model workflow."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from skore_skills.design_consent import has_approved_design, has_unapproved_design
from skore_skills.frame import _raw_rows, modeling_decisions_state
from skore_skills.journal import _reports_for_source_ids, _source_label
from skore_skills.project import require_project, try_open_project
from skore_skills.workspace import snapshot

_MODEL_STATUSES = frozenset({"running", "history", "abandoned"})
_BASELINE_NAME = "baseline"
_BASELINE_TAKEN_STATUSES = frozenset({"backlog", "running", "history", "abandoned"})


def _project_facts(root: Path, *, project: Any | None = None) -> dict[str, Any]:
    if project is None:
        project = require_project(root)
    frame = project.experiments.frame()
    source_ids = (
        [
            row["source_id"] if isinstance(row["source_id"], str) else None
            for _, row in frame.iterrows()
        ]
        if not frame.empty
        else []
    )
    reports = _reports_for_source_ids(project, source_ids)
    facts: dict[str, Any] = {
        "history_names": set(),
        "backlog": [],
        "ideas": [],
        "pending_design": [],
        "approved_unbuilt": [],
        "baseline_taken": False,
    }
    if frame.empty:
        return facts
    for _, row in frame.iterrows():
        status = str(row["status"])
        name = str(row["name"])
        if status in _MODEL_STATUSES:
            facts["history_names"].add(name)
        if name == _BASELINE_NAME and status in _BASELINE_TAKEN_STATUSES:
            facts["baseline_taken"] = True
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
        if status in {"backlog", "running"}:
            if has_unapproved_design(notes):
                facts["pending_design"].append(entry)
            elif (
                has_approved_design(notes)
                and not (root / "experiments" / f"{name}.py").is_file()
            ):
                facts["approved_unbuilt"].append(entry)
        if status == "backlog":
            facts["backlog"].append(entry)
        elif status == "aside":
            facts["ideas"].append(entry)
    return facts


def model_choices(root: Path) -> dict[str, Any]:
    """Return model-entry choices justified by workspace and project evidence."""
    status = snapshot(root)
    project = try_open_project(root)
    if modeling_decisions_state(root, project=project) != "locked" or project is None:
        return {
            "action": "stop",
            "reason": "modeling_decisions_unlocked",
            "modeling_decisions": status["modeling_decisions"],
        }

    facts = _project_facts(root, project=project)
    backlog = facts["backlog"]
    pending_design = facts["pending_design"]
    approved_unbuilt = facts["approved_unbuilt"]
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
    model_names = sorted(facts["history_names"] | experiment_names)

    rows = _raw_rows(root, project=project)
    choices: list[dict[str, str]] = []
    if (
        not model_names
        and not pending_design
        and not approved_unbuilt
        and not facts["baseline_taken"]
    ):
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
        "ideas": facts["ideas"],
        "pending_design": pending_design,
        "approved_unbuilt": approved_unbuilt,
        "choices": choices,
    }


def render_model_choices(root: Path) -> str:
    """Serialize the model-entry choice snapshot as JSON."""
    return json.dumps(model_choices(root), indent=2) + "\n"
