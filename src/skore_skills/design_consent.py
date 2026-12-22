"""Decide whether an experiment's design notes are approved before implementation."""

from __future__ import annotations

import json
import re
from datetime import date
from pathlib import Path
from typing import Any

from skore_skills.gate_context import design_context
from skore_skills.project import find_experiment, is_conflict_error, require_project

_APPROVED_LINE = re.compile(
    r"^(?P<prefix>\s*-\s*\*\*Approved by user on:\*\*)(?P<value>[^\n]*)$",
    re.MULTILINE,
)
_ISO_DATE = re.compile(r"\d{4}-\d{2}-\d{2}")
_FINISHED_STATUSES = frozenset({"history"})
_STOP_STATUSES = frozenset({"aside", "abandoned", "discarded"})
_ASK_CHOICES = ["approve", "modify", "stop"]


def _is_approved_value(value: str) -> bool:
    """Return True when ``value`` is an ISO date (``YYYY-MM-DD``)."""
    text = value.strip().strip("`")
    if _ISO_DATE.fullmatch(text) is None:
        return False
    try:
        date.fromisoformat(text)
    except ValueError:
        return False
    return True


def _approved_date(notes: str) -> str:
    match = _APPROVED_LINE.search(notes)
    if match is None:
        return ""
    value = match.group("value").strip()
    return value if _is_approved_value(value) else ""


def has_design_notes(notes: str | None) -> bool:
    """Return True when ``notes`` carry the design template's approval line."""
    return bool(notes) and _APPROVED_LINE.search(notes or "") is not None


def has_approved_design(notes: str | None) -> bool:
    """Return True when ``notes`` carry an approval date."""
    return bool(notes) and bool(_approved_date(notes or ""))


def has_unapproved_design(notes: str | None) -> bool:
    """Return True when ``notes`` carry the design template's unapproved line."""
    if not notes:
        return False
    match = _APPROVED_LINE.search(notes)
    return match is not None and not _is_approved_value(match.group("value"))


def design_consent(root: Path, name: str) -> dict[str, Any]:
    """Return the design-approval gate for experiment ``name``."""
    cleaned = name.strip()
    if not cleaned:
        raise ValueError("name is required")

    project = require_project(root)
    exp = find_experiment(project, cleaned)
    if exp is None or not exp.notes or not exp.notes.strip():
        return {"name": cleaned, "action": "stop", "reason": "missing_design"}

    if exp.status in _STOP_STATUSES:
        return {"name": cleaned, "action": "stop", "reason": exp.status}
    if exp.status in _FINISHED_STATUSES:
        return {"name": cleaned, "action": "proceed", "reason": exp.status}

    if _approved_date(exp.notes):
        return {"name": cleaned, "action": "proceed", "reason": "approved"}

    # Idea notes without the approval line cannot be approved.
    if not has_design_notes(exp.notes):
        return {"name": cleaned, "action": "stop", "reason": "missing_design"}

    return {
        "name": cleaned,
        "action": "ask",
        "reason": "first_approval",
        "version": exp.version,
        "choices": list(_ASK_CHOICES),
        "context": design_context(root, cleaned, notes=exp.notes),
    }


def render_design_consent(root: Path, name: str) -> str:
    """Serialize the design-consent gate as JSON."""
    return json.dumps(design_consent(root, name), indent=2) + "\n"


def design_approve(
    root: Path,
    name: str,
    *,
    version: int,
    today: date | None = None,
) -> tuple[dict[str, Any], int]:
    """Stamp ``Approved by user on`` in ``experiment.notes`` via ``update_notes``.

    Raises
    ------
    ValueError
        When the experiment or notes are missing, frozen, missing the approval
        line, or already approved.
    """
    cleaned = name.strip()
    if not cleaned:
        raise ValueError("name is required")

    project = require_project(root)
    exp = find_experiment(project, cleaned)
    if exp is None:
        raise ValueError("design notes are missing")

    if exp.version != version:
        return {
            "action": "conflict",
            "reason": "stale_version",
            "name": cleaned,
            "status": exp.status,
            "current_version": exp.version,
            "notes": exp.notes,
        }, 1

    if not exp.notes or not exp.notes.strip():
        raise ValueError("design notes are missing")

    if exp.status in _STOP_STATUSES or exp.status in _FINISHED_STATUSES:
        raise ValueError(f"experiment status is {exp.status}")

    approved_line = _APPROVED_LINE.search(exp.notes)
    if approved_line is None:
        raise ValueError("design notes are missing Approved by user on")
    if _is_approved_value(approved_line.group("value")):
        raise ValueError("design notes are already approved")

    approved_on = (today or date.today()).isoformat()
    updated_notes = (
        f"{exp.notes[: approved_line.start()]}"
        f"{approved_line.group('prefix')} {approved_on}"
        f"{exp.notes[approved_line.end() :]}"
    )
    try:
        stored = exp.update_notes(updated_notes)
    except Exception as exc:
        if is_conflict_error(exc):
            fresh = project.experiments.get(exp.id)
            return {
                "action": "conflict",
                "reason": "stale_version",
                "name": cleaned,
                "status": fresh.status,
                "current_version": fresh.version,
                "notes": fresh.notes,
            }, 1
        raise

    return {
        "action": "approved",
        "name": cleaned,
        "approved_on": approved_on,
        "version": stored.version,
    }, 0


def render_design_approve(root: Path, name: str, *, version: int) -> tuple[str, int]:
    """Stamp design approval and serialize the result as JSON."""
    payload, code = design_approve(root, name, version=version)
    return json.dumps(payload, indent=2) + "\n", code
