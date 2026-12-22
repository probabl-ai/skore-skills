"""Open the configured ``skore.Project`` from ``.skore``."""

from __future__ import annotations

import importlib.util
import re
from pathlib import Path
from typing import Any

import click

from skore_skills.policy import load_policy

JOURNAL_MODES = frozenset({"local", "hub"})
DEFAULT_LOCAL_WORKSPACE = "reports"
MIN_SKORE_VERSION = "0.30.0"
EXPERIMENT_NAME = re.compile(r"[a-z0-9][a-z0-9_-]*")


def validate_experiment_name(name: str) -> str:
    """Return the stripped experiment ``name`` when it is a readable slug.

    The name is reused in ``experiments/<name>.py``, ``audit/<name>.py``,
    ``tests/smoke/test_<name>.py`` and the site, so it must be a lowercase
    slug of letters, digits, hyphens, and underscores.
    """
    cleaned = name.strip()
    if EXPERIMENT_NAME.fullmatch(cleaned) is None:
        raise ValueError(
            f"experiment name {cleaned!r} must be a lowercase slug of letters, "
            "digits, '-' and '_' (for example 'target-encoding')"
        )
    return cleaned


def skore_is_available() -> bool:
    """Return True when ``skore`` can be imported in this interpreter."""
    return importlib.util.find_spec("skore") is not None


def project_locator(root: Path) -> dict[str, Any] | None:
    """Return the configured project locator from ``.skore``, or ``None``.

    A locator is complete when ``skore_mode`` is ``local`` or ``hub``,
    ``project.name`` is set, and (for ``hub``) ``project.workspace`` is set.
    Local mode defaults ``workspace`` to ``<root>/reports`` when omitted.
    """
    policy = load_policy(root)
    mode = policy.get("skore_mode")
    if mode not in JOURNAL_MODES:
        return None
    proj = policy.get("project")
    if not isinstance(proj, dict):
        return None
    name = proj.get("name")
    if not isinstance(name, str) or not name.strip():
        return None
    cleaned_name = name.strip()
    workspace = proj.get("workspace")
    if mode == "local":
        raw_ws = (
            workspace.strip()
            if isinstance(workspace, str) and workspace.strip()
            else DEFAULT_LOCAL_WORKSPACE
        )
        ws_path = Path(raw_ws)
        resolved = ws_path if ws_path.is_absolute() else (root / ws_path)
        return {
            "mode": "local",
            "name": cleaned_name,
            "workspace": str(resolved),
        }
    if not isinstance(workspace, str) or not workspace.strip():
        return None
    cleaned_ws = workspace.strip()
    if "/" in cleaned_ws:
        raise ValueError("hub workspace must not contain '/'")
    locator: dict[str, Any] = {
        "mode": "hub",
        "name": cleaned_name,
        "workspace": cleaned_ws,
    }
    host = proj.get("host")
    if isinstance(host, str) and host.strip():
        locator["host"] = host.strip()
    return locator


def open_project(root: Path | str | None = None) -> Any:
    """Open the ``skore.Project`` described by ``.skore`` under ``root``.

    Parameters
    ----------
    root : pathlib.Path or str, optional
        Workspace root containing ``.skore``. Defaults to ``Path.cwd()``.

    Returns
    -------
    skore.Project
        Opened project handle.

    Raises
    ------
    ValueError
        When ``.skore`` does not define a valid local or hub locator.
    ImportError
        When ``skore`` is not installed in the active environment.
    """
    base = Path.cwd() if root is None else Path(root)
    locator = project_locator(base)
    if locator is None:
        raise ValueError(
            "project locator is not configured in .skore "
            "(set skore_mode and project.name, plus project.workspace for hub)"
        )
    import skore

    kwargs: dict[str, Any] = {
        "mode": locator["mode"],
        "workspace": locator["workspace"],
    }
    if "host" in locator:
        kwargs["host"] = locator["host"]
    if locator["mode"] == "local":
        Path(locator["workspace"]).mkdir(parents=True, exist_ok=True)
    if not hasattr(skore.Project, "journal"):
        raise ImportError(
            f"skore {getattr(skore, '__version__', 'unknown')} does not provide "
            f"the project journal (needs skore >= {MIN_SKORE_VERSION}); "
            "upgrade skore in the project environment"
        )
    return skore.Project(name=locator["name"], **kwargs)


class ProjectOpenError(click.ClickException):
    """The configured skore project exists in ``.skore`` but cannot be opened."""


def _open_with_hint(root: Path, locator: dict[str, Any]) -> Any:
    """Open the configured project, wrapping backend failures with a hint."""
    try:
        return open_project(root)
    except Exception as exc:
        message = (
            f"Could not open the skore project {locator['name']!r} "
            f"({locator['mode']} mode): {exc}"
        )
        if locator["mode"] == "hub":
            message += (
                "\nCheck the network connection, the API key "
                "(SKORE_HUB_API_KEY or `skore hub api-key list`), and the "
                "workspace and host recorded in .skore."
            )
        raise ProjectOpenError(message) from exc


def _local_workspace_needs_init(workspace: Path) -> bool:
    """Return whether a local workspace directory is absent or empty.

    Empty or absent workspace directories would be initialized by skore on
    open. Read-only callers must not create them, so they treat such a
    project as not yet initialized instead of opening it.
    """
    if not workspace.exists():
        return True
    return workspace.is_dir() and not any(workspace.iterdir())


def local_workspace_uninitialized(locator: dict[str, Any] | None) -> bool:
    """Return True for a local locator whose workspace is absent or empty."""
    if locator is None or locator["mode"] != "local":
        return False
    return _local_workspace_needs_init(Path(locator["workspace"]))


def require_project(root: Path) -> Any:
    """Open the configured project, raising ``ValueError`` when unconfigured.

    Unlike :func:`try_open_project`, this allows skore to initialize an absent
    local workspace (used by commands that write or read an empty journal).
    Configured projects that fail to open raise :class:`ProjectOpenError`
    with the same actionable hint as :func:`try_open_project`.
    """
    locator = project_locator(root)
    if locator is None:
        raise ValueError(
            "project locator is not configured in .skore "
            "(set skore_mode and project.name, plus project.workspace for hub)"
        )
    if not skore_is_available():
        raise ImportError(
            "skore is not installed in the active environment; "
            "upgrade skore in the project environment"
        )
    return _open_with_hint(root, locator)


def try_open_project(root: Path) -> Any | None:
    """Open the configured project, or return ``None`` when none is configured.

    ``None`` means ``skore`` is not importable, ``.skore`` has no project
    locator yet, or a configured local workspace has not been initialized yet.
    Read-only callers therefore never create a local skore workspace. A
    configured project that fails to open (invalid locator, Hub authentication
    or network failure, an old ``skore``) raises :class:`ProjectOpenError` so
    callers never mistake it for an empty journal.
    """
    if not skore_is_available():
        return None
    try:
        locator = project_locator(root)
    except ValueError as exc:
        raise ProjectOpenError(f"Invalid project locator in .skore: {exc}") from exc
    if locator is None:
        return None
    if locator["mode"] == "local" and _local_workspace_needs_init(
        Path(locator["workspace"])
    ):
        return None
    return _open_with_hint(root, locator)


def find_experiment(project: Any, name: str) -> Any | None:
    """Return the ``Experiment`` handle matching ``name``, or ``None``."""
    cleaned = name.strip()
    if not cleaned:
        return None
    frame = project.experiments.frame()
    if frame.empty:
        return None
    matches = frame[frame["name"] == cleaned]
    if matches.empty:
        return None
    return project.experiments.get(str(matches.iloc[0]["id"]))


def is_conflict_error(exc: Exception) -> bool:
    """Return True when ``exc`` is ``skore._exceptions.JournalConflictError``."""
    try:
        from skore._exceptions import JournalConflictError
    except ImportError:
        return False
    return isinstance(exc, JournalConflictError)
