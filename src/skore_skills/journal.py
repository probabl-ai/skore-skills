"""Read and write skore project journal records and experiments."""

from __future__ import annotations

import json
from collections.abc import Callable
from importlib.resources import files
from pathlib import Path
from typing import Any

from skore_skills.project import (
    find_experiment,
    is_conflict_error,
    local_workspace_uninitialized,
    project_locator,
    require_project,
    validate_experiment_name,
)


def _experiment_dict(
    exp: Any,
    *,
    reports_by_id: dict[str, str] | None = None,
) -> dict[str, Any]:
    source = _source_label(
        exp.source_id,
        exp.check_code,
        reports_by_id or {},
    )
    return {
        "id": exp.id,
        "name": exp.name,
        "status": exp.status,
        "question": exp.question,
        "notes": exp.notes,
        "source_id": exp.source_id,
        "check_code": exp.check_code,
        "source": source,
        "abandon_reason": exp.abandon_reason,
        "version": exp.version,
        "created_at": exp.created_at,
        "updated_at": exp.updated_at,
    }


def _reports_by_canonical_id(project: Any) -> dict[str, str]:
    """Return ``canonical_report_id -> report_key`` from ``project.summarize()``."""
    frame = project.summarize().frame()
    if frame.empty:
        return {}
    mapping: dict[str, str] = {}
    has_report_id = "report_id" in frame.columns
    has_key = "key" in frame.columns
    for idx, row in frame.iterrows():
        backend_id = str(idx[1] if isinstance(idx, tuple) else idx)
        canonical = (
            str(row["report_id"])
            if has_report_id and row["report_id"] is not None
            else backend_id
        )
        key = str(row["key"]) if has_key and row["key"] is not None else canonical
        mapping[canonical] = key
    return mapping


def _source_label(
    source_id: str | None,
    check_code: str | None,
    reports_by_id: dict[str, str],
) -> str:
    if check_code:
        report = reports_by_id.get(source_id, source_id) if source_id else "?"
        return f"audit:{report}:checks.{check_code}"
    if source_id:
        report = reports_by_id.get(source_id, source_id)
        return f"design:{report}"
    return "user"


def _reports_for_source_ids(
    project: Any, source_ids: list[str | None] | tuple[str | None, ...]
) -> dict[str, str]:
    """Return report labels only when some row actually has a source id."""
    if not any(isinstance(source_id, str) and source_id for source_id in source_ids):
        return {}
    return _reports_by_canonical_id(project)


def _reports_for_experiment(project: Any, exp: Any) -> dict[str, str]:
    return _reports_for_source_ids(project, [exp.source_id])


def _optional_text(value: Any) -> str | None:
    return value if isinstance(value, str) and value else None


def _frame_row_dict(row: Any, reports_by_id: dict[str, str]) -> dict[str, Any]:
    """Serialize one ``Experiments.frame()`` row without re-reading the handle."""
    source_id = _optional_text(row["source_id"])
    check_code = _optional_text(row["check_code"])
    return {
        "id": str(row["id"]),
        "name": str(row["name"]),
        "status": str(row["status"]),
        "question": str(row["question"]),
        "notes": _optional_text(row["notes"]),
        "source_id": source_id,
        "check_code": check_code,
        "source": _source_label(source_id, check_code, reports_by_id),
        "abandon_reason": _optional_text(row["abandon_reason"]),
        "version": int(row["version"]),
        "created_at": str(row["created_at"]),
        "updated_at": str(row["updated_at"]),
    }


def _duplicate_conflict_kind(
    project: Any, name: str, source_id: str | None, check_code: str | None
) -> str:
    """Return ``name`` or ``check`` for a create conflict, or ``unknown``."""
    frame = project.experiments.frame()
    if frame.empty:
        return "unknown"
    for _, row in frame.iterrows():
        if str(row["name"]) == name:
            return "name"
    if check_code:
        for _, row in frame.iterrows():
            row_source = row["source_id"] if isinstance(row["source_id"], str) else None
            if (
                row_source == source_id
                and _optional_text(row["check_code"]) == check_code
            ):
                return "check"
    return "unknown"


def render_experiment_template(name: str, question: str | None = None) -> str:
    """Return the experiment notes template rendered for ``name``."""
    cleaned = name.strip()
    if not cleaned:
        raise ValueError("experiment name is required")
    body = (
        files("skore_skills")
        .joinpath("data/experiment_design.md")
        .read_text(encoding="utf-8")
    )
    rendered = body.replace("<name>", cleaned)
    if question is not None and question.strip():
        rendered = rendered.replace(
            "<one sentence: what we are trying to learn>",
            question.strip(),
            1,
        )
    return rendered


def journal_show(root: Path) -> dict[str, Any]:
    """Return the project journal records and experiment counts."""
    locator = project_locator(root)
    if local_workspace_uninitialized(locator):
        assert locator is not None
        return {
            "project": locator["name"],
            "mode": locator["mode"],
            "objective": {"text": "", "version": 0, "updated_at": None},
            "context": {"text": "", "version": 0, "updated_at": None},
            "modelling_decisions": {
                "values": {},
                "version": 0,
                "updated_at": None,
            },
            "experiments_by_status": {},
        }
    project = require_project(root)
    record = project.journal()
    frame = project.experiments.frame()
    counts: dict[str, int] = {}
    if not frame.empty:
        for status, group in frame.groupby("status"):
            counts[str(status)] = len(group)
    return {
        "project": project.name,
        "mode": project.mode,
        "objective": record["objective"],
        "context": record["context"],
        "modelling_decisions": record["modelling_decisions"],
        "experiments_by_status": counts,
    }


def _set_project_text(
    root: Path,
    field: str,
    writer: Callable[[Any, str, int], Any],
    text: str,
    version: int,
) -> tuple[dict[str, Any], int]:
    project = require_project(root)
    try:
        stored = writer(project, text, version)
    except Exception as exc:
        if is_conflict_error(exc):
            current = project.journal()[field]
            return {
                "action": "conflict",
                "reason": "stale_version",
                "field": field,
                "current": current,
            }, 1
        raise
    return {"action": "updated", "field": field, "record": stored}, 0


def journal_set_objective(
    root: Path, text: str, version: int
) -> tuple[dict[str, Any], int]:
    """Write project objective with optimistic concurrency check."""
    return _set_project_text(
        root, "objective", lambda p, t, v: p.set_objective(t, v), text, version
    )


def journal_set_context(
    root: Path, text: str, version: int
) -> tuple[dict[str, Any], int]:
    """Write project context with optimistic concurrency check."""
    return _set_project_text(
        root, "context", lambda p, t, v: p.set_context(t, v), text, version
    )


def experiment_list(root: Path, *, status: str | None = None) -> dict[str, Any]:
    """List experiments stored in the project, optionally filtered by status."""
    project = require_project(root)
    frame = project.experiments.frame()
    items: list[dict[str, Any]] = []
    if not frame.empty:
        if status is not None:
            frame = frame[frame["status"].astype(str) == status]
        source_ids = [
            row["source_id"] if isinstance(row["source_id"], str) else None
            for _, row in frame.iterrows()
        ]
        reports = _reports_for_source_ids(project, source_ids)
        items = [
            _frame_row_dict(row, reports) for _, row in frame.iterrows()
        ]
    return {"experiments": items}


def experiment_show(root: Path, name: str) -> tuple[dict[str, Any], int]:
    """Return one experiment record by ``name``."""
    project = require_project(root)
    exp = find_experiment(project, name)
    if exp is None:
        return {"action": "stop", "reason": "missing_experiment", "name": name}, 1
    reports = _reports_for_experiment(project, exp)
    return {
        "action": "proceed",
        "experiment": _experiment_dict(exp, reports_by_id=reports),
    }, 0


def experiment_create(
    root: Path,
    name: str,
    question: str,
    *,
    status: str = "aside",
    notes: str | None = None,
    template: bool = False,
    source_id: str | None = None,
    check_code: str | None = None,
) -> tuple[dict[str, Any], int]:
    """Create one experiment in the project."""
    import skore.agent

    name = validate_experiment_name(name)
    project = require_project(root)
    final_notes = notes
    if template and final_notes is None:
        final_notes = render_experiment_template(name, question)
    try:
        created = skore.agent.create_experiment(
            project,
            name,
            question,
            status=status,  # type: ignore[arg-type]
            notes=final_notes,
            source_id=source_id,
            check_code=check_code,
        )
    except Exception as exc:
        if is_conflict_error(exc):
            return {
                "action": "conflict",
                "reason": "duplicate",
                "conflict": _duplicate_conflict_kind(
                    project, name, source_id, check_code
                ),
                "name": name,
                "detail": str(exc),
            }, 1
        raise
    reports = _reports_for_experiment(project, created)
    return {
        "action": "created",
        "experiment": _experiment_dict(created, reports_by_id=reports),
    }, 0


def _conflict_payload(
    exp: Any, project: Any, *, reason: str = "stale_version"
) -> tuple[dict[str, Any], int]:
    reports = _reports_for_experiment(project, exp)
    return {
        "action": "conflict",
        "reason": reason,
        "name": exp.name,
        "current": _experiment_dict(exp, reports_by_id=reports),
    }, 1


def _run_transition(
    root: Path,
    name: str,
    *,
    action: str,
    version: int,
    mutate: Callable[[Any], Any],
    noop_status: str | None = None,
    conflict_reason: Callable[[Any], str] | None = None,
) -> tuple[dict[str, Any], int]:
    project = require_project(root)
    exp = find_experiment(project, name)
    if exp is None:
        return {"action": "stop", "reason": "missing_experiment", "name": name}, 1
    if noop_status is not None and exp.status == noop_status:
        reports = _reports_for_experiment(project, exp)
        return {
            "action": action,
            "experiment": _experiment_dict(exp, reports_by_id=reports),
        }, 0
    if exp.version != version:
        reason = conflict_reason(exp) if conflict_reason else "stale_version"
        return _conflict_payload(exp, project, reason=reason)
    try:
        updated = mutate(exp)
    except Exception as exc:
        if is_conflict_error(exc):
            fresh = project.experiments.get(exp.id)
            reason = conflict_reason(fresh) if conflict_reason else "stale_version"
            return _conflict_payload(fresh, project, reason=reason)
        raise
    reports = _reports_for_experiment(project, updated)
    return {
        "action": action,
        "experiment": _experiment_dict(updated, reports_by_id=reports),
    }, 0


def experiment_decide(
    root: Path, name: str, status: str, *, version: int
) -> tuple[dict[str, Any], int]:
    """Move an experiment between ``aside`` and ``discarded``."""
    return _run_transition(
        root,
        name,
        action="updated",
        version=version,
        mutate=lambda exp: exp.decide(status),
        noop_status=status,
    )


def experiment_promote(
    root: Path,
    name: str,
    *,
    notes: str | None = None,
    version: int,
) -> tuple[dict[str, Any], int]:
    """Promote an ``aside`` experiment to ``backlog``."""
    return _run_transition(
        root,
        name,
        action="updated",
        version=version,
        mutate=lambda exp: exp.promote(notes=notes),
        noop_status="backlog",
    )


def experiment_update_notes(
    root: Path,
    name: str,
    *,
    text: str | None = None,
    append: str | None = None,
    version: int,
) -> tuple[dict[str, Any], int]:
    """Replace or append to an experiment's ``notes``."""
    if (text is None) == (append is None):
        raise ValueError("provide exactly one of text or append")

    def _mutate(exp: Any) -> Any:
        if append is not None:
            existing = (exp.notes or "").rstrip()
            addition = append.strip()
            new_notes = f"{existing}\n\n{addition}" if existing else addition
        else:
            assert text is not None
            new_notes = text
        return exp.update_notes(new_notes)

    return _run_transition(
        root, name, action="updated", version=version, mutate=_mutate
    )


def experiment_start(
    root: Path, name: str, *, version: int
) -> tuple[dict[str, Any], int]:
    """Move a ``backlog`` experiment to ``running``."""
    return _run_transition(
        root,
        name,
        action="started",
        version=version,
        mutate=lambda exp: exp.start(),
        conflict_reason=lambda exp: (
            "already_running" if exp.status == "running" else "stale_version"
        ),
    )


def experiment_release(
    root: Path, name: str, *, version: int
) -> tuple[dict[str, Any], int]:
    """Release a ``running`` experiment back to ``backlog``."""
    return _run_transition(
        root,
        name,
        action="released",
        version=version,
        mutate=lambda exp: exp.release(),
    )


def experiment_abandon(
    root: Path, name: str, reason: str, *, version: int
) -> tuple[dict[str, Any], int]:
    """Abandon a ``running`` experiment with ``reason``."""
    return _run_transition(
        root,
        name,
        action="abandoned",
        version=version,
        mutate=lambda exp: exp.abandon(reason),
    )


def render_json(payload: dict[str, Any]) -> str:
    """Serialize a journal or experiment payload as JSON."""
    return json.dumps(payload, indent=2) + "\n"
