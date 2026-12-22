"""Tests for ``skore_skills.project`` locator and project opening."""

from __future__ import annotations

from pathlib import Path

import pytest
import skore.agent

from skore_skills.policy import set_policy_value
from skore_skills.project import (
    ProjectOpenError,
    find_experiment,
    is_conflict_error,
    open_project,
    project_locator,
    require_project,
    try_open_project,
)
from skore_skills.workspace import snapshot
from tests.skore_skills.conftest import configure_local_project


def test_project_locator_none_when_incomplete(tmp_path: Path) -> None:
    assert project_locator(tmp_path) is None
    assert try_open_project(tmp_path) is None

    set_policy_value(tmp_path, "skore_mode", "local")
    assert project_locator(tmp_path) is None

    set_policy_value(tmp_path, "skore_mode", "mlflow")
    set_policy_value(tmp_path, "project.name", "demo")
    assert project_locator(tmp_path) is None

    set_policy_value(tmp_path, "skore_mode", "hub")
    assert project_locator(tmp_path) is None


def test_project_locator_local_defaults_workspace_to_reports(tmp_path: Path) -> None:
    set_policy_value(tmp_path, "skore_mode", "local")
    set_policy_value(tmp_path, "project.name", "housing")

    locator = project_locator(tmp_path)
    assert locator == {
        "mode": "local",
        "name": "housing",
        "workspace": str(tmp_path / "reports"),
    }


def test_project_locator_hub_carries_workspace_and_optional_host(
    tmp_path: Path,
) -> None:
    set_policy_value(tmp_path, "skore_mode", "hub")
    set_policy_value(tmp_path, "project.name", "housing")
    set_policy_value(tmp_path, "project.workspace", "acme")
    set_policy_value(tmp_path, "project.host", "https://skore.probabl.ai")

    assert project_locator(tmp_path) == {
        "mode": "hub",
        "name": "housing",
        "workspace": "acme",
        "host": "https://skore.probabl.ai",
    }


def test_open_project_raises_when_unconfigured(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="project locator is not configured"):
        open_project(tmp_path)


def test_open_project_and_find_experiment_round_trip(tmp_path: Path) -> None:
    project = configure_local_project(tmp_path, name="housing")
    assert project.name == "housing"
    assert project.mode == "local"
    assert find_experiment(project, "missing") is None
    assert find_experiment(project, "  ") is None

    created = skore.agent.create_experiment(project, "baseline", "Does dummy work?")
    found = find_experiment(project, "baseline")
    assert found is not None
    assert found.id == created.id


def test_is_conflict_error() -> None:
    from skore._exceptions import JournalConflictError

    assert is_conflict_error(JournalConflictError("stale")) is True
    assert is_conflict_error(ValueError("other")) is False


def test_project_locator_rejects_hub_workspace_with_slash(tmp_path: Path) -> None:
    set_policy_value(tmp_path, "project.workspace", "acme/team")
    set_policy_value(tmp_path, "skore_mode", "hub")
    set_policy_value(tmp_path, "project.name", "housing")

    with pytest.raises(ValueError, match="must not contain '/'"):
        project_locator(tmp_path)
    with pytest.raises(ProjectOpenError, match="must not contain '/'"):
        try_open_project(tmp_path)


def test_open_project_forwards_hub_host(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import skore

    set_policy_value(tmp_path, "skore_mode", "hub")
    set_policy_value(tmp_path, "project.name", "housing")
    set_policy_value(tmp_path, "project.workspace", "acme")
    set_policy_value(tmp_path, "project.host", "https://hub.example")

    captured: dict[str, object] = {}

    class _FakeProject:
        def __new__(cls, **kwargs: object) -> str:  # type: ignore[misc]
            captured.update(kwargs)
            return "hub-project"

        def journal(self) -> None: ...

    monkeypatch.setattr(skore, "Project", _FakeProject)
    assert open_project(tmp_path) == "hub-project"
    assert captured == {
        "name": "housing",
        "mode": "hub",
        "workspace": "acme",
        "host": "https://hub.example",
    }


def test_open_project_rejects_skore_without_journal(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import skore

    configure_local_project(tmp_path, name="housing")

    class _OldProject:
        def __init__(self, **kwargs: object) -> None:
            raise AssertionError("must not be constructed")

    monkeypatch.setattr(skore, "Project", _OldProject)
    with pytest.raises(ImportError, match="skore >= 0.30.0"):
        open_project(tmp_path)


def test_try_open_project_surfaces_open_failures(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    set_policy_value(tmp_path, "skore_mode", "hub")
    set_policy_value(tmp_path, "project.name", "housing")
    set_policy_value(tmp_path, "project.workspace", "acme")

    def _fail(root: Path) -> None:
        raise RuntimeError("401 Unauthorized")

    monkeypatch.setattr("skore_skills.project.open_project", _fail)
    with pytest.raises(ProjectOpenError, match="401 Unauthorized") as info:
        try_open_project(tmp_path)
    assert "hub mode" in info.value.message
    assert "api-key" in info.value.message

    with pytest.raises(ProjectOpenError, match="401 Unauthorized") as info:
        require_project(tmp_path)
    assert "hub mode" in info.value.message
    assert "api-key" in info.value.message


def test_try_open_project_does_not_initialize_local_workspace(
    tmp_path: Path,
) -> None:
    """Read-only status/snapshot calls do not create reports/ or .SKORE_WORKSPACE."""
    set_policy_value(tmp_path, "skore_mode", "local")
    set_policy_value(tmp_path, "project.name", "housing")

    assert try_open_project(tmp_path) is None
    assert snapshot(tmp_path)["modeling_decisions"] == "missing"
    assert not (tmp_path / "reports").exists()
