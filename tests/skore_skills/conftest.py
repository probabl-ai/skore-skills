"""Shared fixtures and helpers for ``skore_skills`` tests."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

from skore_skills.env import IN_DEV_ENV
from skore_skills.policy import set_policy_value
from skore_skills.project import open_project


@pytest.fixture(autouse=True)
def _skip_dev_reexec(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv(IN_DEV_ENV, "1")


def configure_local_project(
    root: Path,
    *,
    name: str = "demo-project",
    workspace: str = "reports",
    scaffold_src: bool = True,
) -> Any:
    """Configure ``.skore`` for a local skore Project and return it."""
    if scaffold_src:
        (root / "src").mkdir(parents=True, exist_ok=True)
    set_policy_value(root, "skore_mode", "local")
    set_policy_value(root, "project.name", name)
    set_policy_value(root, "project.workspace", workspace)
    return open_project(root)
