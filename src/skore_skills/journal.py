"""Read and write skore project journal records and experiments."""

from __future__ import annotations

import json
from importlib.resources import files
from pathlib import Path
from typing import Any

from skore_skills.project import find_experiment, is_conflict_error, open_project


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
    project = open_project(root)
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


def journal_set_objective(
    root: Path, text: str, version: int
) -> tuple[dict[str, Any], int]:
    """Write project objective with optimistic concurrency check."""
    project = open_project(root)
    try:
        stored = project.set_objective(text, version)
    except Exception as exc:
        if is_conflict_error(exc):
            current = project.journal()["objective"]
            return {
                "action": "conflict",
                "reason": "stale_version",
                "field": "objective",
                "current": current,
            }, 1
        raise
    return {"action": "updated", "field": "objective", "record": stored}, 0


def journal_set_context(
    root: Path, text: str, version: int
) -> tuple[dict[str, Any], int]:
    """Write project context with optimistic concurrency check."""
    project = open_project(root)
    try:
        stored = project.set_context(text, version)
    except Exception as exc:
        if is_conflict_error(exc):
            current = project.journal()["context"]
            return {
                "action": "conflict",
                "reason": "stale_version",
                "field": "context",
                "current": current,
            }, 1
        raise
    return {"action": "updated", "field": "context", "record": stored}, 0


def experiment_list(root: Path, *, status: str | None = None) -> dict[str, Any]:
    """List experiments stored in the project, optionally filtered by status."""
    project = open_project(root)
    frame = project.experiments.frame()
    reports = _reports_by_canonical_id(project)
    items: list[dict[str, Any]] = []
    if not frame.empty:
        for _, row in frame.iterrows():
            if status is not None and str(row["status"]) != status:
                continue
            exp = project.experiments.get(str(row["id"]))
            items.append(_experiment_dict(exp, reports_by_id=reports))
    return {"experiments": items}


def experiment_show(root: Path, name: str) -> tuple[dict[str, Any], int]:
    """Return one experiment record by ``name``."""
    project = open_project(root)
    exp = find_experiment(project, name)
    if exp is None:
        return {"action": "stop", "reason": "missing_experiment", "name": name}, 1
    reports = _reports_by_canonical_id(project)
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

    project = open_project(root)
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
                "name": name,
                "detail": str(exc),
            }, 1
        raise
    reports = _reports_by_canonical_id(project)
    return {
        "action": "created",
        "experiment": _experiment_dict(created, reports_by_id=reports),
    }, 0


def _stale_conflict(exp: Any, project: Any) -> tuple[dict[str, Any], int]:
    reports = _reports_by_canonical_id(project)
    return {
        "action": "conflict",
        "reason": "stale_version",
        "name": exp.name,
        "current": _experiment_dict(exp, reports_by_id=reports),
    }, 1


def _load_for_write(
    root: Path, name: str, version: int | None
) -> tuple[Any, Any, tuple[dict[str, Any], int] | None]:
    project = open_project(root)
    exp = find_experiment(project, name)
    if exp is None:
        return (
            project,
            None,
            ({"action": "stop", "reason": "missing_experiment", "name": name}, 1),
        )
    if version is not None and exp.version != version:
        return project, exp, _stale_conflict(exp, project)
    return project, exp, None


def experiment_decide(
    root: Path, name: str, status: str, *, version: int | None = None
) -> tuple[dict[str, Any], int]:
    """Move an experiment between ``aside`` and ``discarded``."""
    project, exp, err = _load_for_write(root, name, version)
    if err is not None:
        return err
    try:
        updated = exp.decide(status)
    except Exception as exc:
        if is_conflict_error(exc):
            fresh = project.experiments.get(exp.id)
            return _stale_conflict(fresh, project)
        raise
    reports = _reports_by_canonical_id(project)
    return {
        "action": "updated",
        "experiment": _experiment_dict(updated, reports_by_id=reports),
    }, 0


def experiment_promote(
    root: Path,
    name: str,
    *,
    notes: str | None = None,
    version: int | None = None,
) -> tuple[dict[str, Any], int]:
    """Promote an ``aside`` experiment to ``backlog``."""
    project, exp, err = _load_for_write(root, name, version)
    if err is not None:
        return err
    try:
        updated = exp.promote(notes=notes)
    except Exception as exc:
        if is_conflict_error(exc):
            fresh = project.experiments.get(exp.id)
            return _stale_conflict(fresh, project)
        raise
    reports = _reports_by_canonical_id(project)
    return {
        "action": "updated",
        "experiment": _experiment_dict(updated, reports_by_id=reports),
    }, 0


def experiment_update_notes(
    root: Path,
    name: str,
    *,
    text: str | None = None,
    append: str | None = None,
    version: int | None = None,
) -> tuple[dict[str, Any], int]:
    """Replace or append to an experiment's ``notes``."""
    if (text is None) == (append is None):
        raise ValueError("provide exactly one of text or append")
    project, exp, err = _load_for_write(root, name, version)
    if err is not None:
        return err
    if append is not None:
        existing = (exp.notes or "").rstrip()
        addition = append.strip()
        new_notes = f"{existing}\n\n{addition}" if existing else addition
    else:
        assert text is not None
        new_notes = text
    try:
        updated = exp.update_notes(new_notes)
    except Exception as exc:
        if is_conflict_error(exc):
            fresh = project.experiments.get(exp.id)
            return _stale_conflict(fresh, project)
        raise
    reports = _reports_by_canonical_id(project)
    return {
        "action": "updated",
        "experiment": _experiment_dict(updated, reports_by_id=reports),
    }, 0


def experiment_start(
    root: Path, name: str, *, version: int | None = None
) -> tuple[dict[str, Any], int]:
    """Move a ``backlog`` experiment to ``running``."""
    project, exp, err = _load_for_write(root, name, version)
    if err is not None:
        return err
    try:
        updated = exp.start()
    except Exception as exc:
        if is_conflict_error(exc):
            fresh = project.experiments.get(exp.id)
            reason = (
                "already_running" if fresh.status == "running" else "stale_version"
            )
            reports = _reports_by_canonical_id(project)
            return {
                "action": "conflict",
                "reason": reason,
                "name": fresh.name,
                "current": _experiment_dict(fresh, reports_by_id=reports),
            }, 1
        raise
    reports = _reports_by_canonical_id(project)
    return {
        "action": "started",
        "experiment": _experiment_dict(updated, reports_by_id=reports),
    }, 0


def experiment_release(
    root: Path, name: str, *, version: int | None = None
) -> tuple[dict[str, Any], int]:
    """Release a ``running`` experiment back to ``backlog``."""
    project, exp, err = _load_for_write(root, name, version)
    if err is not None:
        return err
    try:
        updated = exp.release()
    except Exception as exc:
        if is_conflict_error(exc):
            fresh = project.experiments.get(exp.id)
            return _stale_conflict(fresh, project)
        raise
    reports = _reports_by_canonical_id(project)
    return {
        "action": "released",
        "experiment": _experiment_dict(updated, reports_by_id=reports),
    }, 0


def experiment_abandon(
    root: Path, name: str, reason: str, *, version: int | None = None
) -> tuple[dict[str, Any], int]:
    """Abandon a ``running`` experiment with ``reason``."""
    project, exp, err = _load_for_write(root, name, version)
    if err is not None:
        return err
    try:
        updated = exp.abandon(reason)
    except Exception as exc:
        if is_conflict_error(exc):
            fresh = project.experiments.get(exp.id)
            return _stale_conflict(fresh, project)
        raise
    reports = _reports_by_canonical_id(project)
    return {
        "action": "abandoned",
        "experiment": _experiment_dict(updated, reports_by_id=reports),
    }, 0


def render_json(payload: dict[str, Any]) -> str:
    """Serialize a journal or experiment payload as JSON."""
    return json.dumps(payload, indent=2) + "\n"
