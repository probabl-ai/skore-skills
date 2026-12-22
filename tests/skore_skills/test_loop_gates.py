"""Tests for loop artifacts, loop locator, and loop notebooks."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest
from click.testing import CliRunner

from skore_skills.cli import cli
from skore_skills.loop import (
    MISSING_LOCATOR,
    loop_artifacts,
    loop_locator,
    loop_notebooks,
)


def _touch(path: Path, text: str = "x\n") -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def test_artifacts_smoke_missing(tmp_path: Path) -> None:
    payload = loop_artifacts(tmp_path, "baseline")
    assert payload["action"] == "stop"
    assert payload["reason"] == "smoke_missing"


def test_artifacts_evaluate_incomplete(tmp_path: Path) -> None:
    _touch(tmp_path / "tests" / "smoke" / "test_baseline.py")
    _touch(tmp_path / "experiments" / "baseline.py")
    payload = loop_artifacts(tmp_path, "baseline")
    assert payload["action"] == "evaluate_incomplete"
    assert payload["files"]["experiment"] is True


def test_artifacts_audit_then_record(tmp_path: Path) -> None:
    name = "baseline"
    _touch(tmp_path / "tests" / "smoke" / f"test_{name}.py")
    _touch(tmp_path / "scratch" / "results" / name / "report.html")
    payload = loop_artifacts(tmp_path, name)
    assert payload["action"] == "audit"
    _touch(tmp_path / "scratch" / "audit" / name / "audit.md")
    payload = loop_artifacts(tmp_path, name)
    assert payload["action"] == "record"


def test_empty_name_raises() -> None:
    with pytest.raises(ValueError, match="name is required"):
        loop_artifacts(Path("."), " ")
    with pytest.raises(ValueError, match="name is required"):
        loop_locator(Path("."), " ")
    with pytest.raises(ValueError, match="name is required"):
        loop_notebooks(Path("."), " ")


def test_locator_file_then_audit_then_missing(tmp_path: Path) -> None:
    name = "baseline"
    assert loop_locator(tmp_path, name)["locator"] == MISSING_LOCATOR
    audit = tmp_path / "audit" / f"{name}.py"
    _touch(
        audit,
        "# %% [markdown]\n# ## Persisted report\n#\n"
        "# local workspace: [reports/](../reports/) · id: abc\n",
    )
    scraped = loop_locator(tmp_path, name)
    assert scraped["reason"] == "audit"
    assert "id: abc" in scraped["locator"]
    _touch(
        tmp_path / "scratch" / "results" / name / "locator.txt",
        "hub · id: from-file\n",
    )
    from_file = loop_locator(tmp_path, name)
    assert from_file["reason"] == "file"
    assert from_file["locator"] == "hub · id: from-file"


def test_locator_ignores_placeholder_audit_cell(tmp_path: Path) -> None:
    name = "baseline"
    _touch(
        tmp_path / "audit" / f"{name}.py",
        "# %% [markdown]\n# ## Persisted report\n#\n# <REPORT_LOCATOR>\n",
    )
    payload = loop_locator(tmp_path, name)
    assert payload["reason"] == "missing"
    assert payload["locator"] == MISSING_LOCATOR


def test_cli_artifacts_and_locator(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)
    missing = CliRunner().invoke(cli, ["loop", "artifacts", "--name", "baseline"])
    assert missing.exit_code == 1
    assert json.loads(missing.output)["action"] == "stop"

    _touch(tmp_path / "tests" / "smoke" / "test_baseline.py")
    _touch(tmp_path / "scratch" / "results" / "baseline" / "report.html")
    ready = CliRunner().invoke(cli, ["loop", "artifacts", "--name", "baseline"])
    assert ready.exit_code == 0
    assert json.loads(ready.output)["action"] == "audit"

    loc = CliRunner().invoke(cli, ["loop", "locator", "--name", "baseline"])
    assert loc.exit_code == 0
    assert json.loads(loc.output)["locator"] == MISSING_LOCATOR

    no_name = CliRunner().invoke(cli, ["loop", "artifacts"])
    assert no_name.exit_code == 2


def test_locator_without_persisted_cell_is_missing(tmp_path: Path) -> None:
    """An audit file that never records a locator does not invent one."""
    name = "baseline"
    _touch(tmp_path / "audit" / f"{name}.py", "# %%\nprint('no locator')\n")
    payload = loop_locator(tmp_path, name)
    assert payload["reason"] == "missing"
    assert payload["locator"] == MISSING_LOCATOR


def test_cli_rejects_blank_name(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A blank name is a usage error for the loop commands."""
    monkeypatch.chdir(tmp_path)
    artifacts = CliRunner().invoke(cli, ["loop", "artifacts", "--name", "  "])
    locator = CliRunner().invoke(cli, ["loop", "locator", "--name", "  "])
    notebooks = CliRunner().invoke(cli, ["loop", "notebooks", "--name", "  "])
    assert artifacts.exit_code != 0
    assert locator.exit_code != 0
    assert notebooks.exit_code != 0
    assert "name is required" in artifacts.output
    assert "name is required" in locator.output
    assert "name is required" in notebooks.output


def _policy(root: Path, *, notebooks: bool | None, site: bool | None = None) -> None:
    payload = {"workspace": {"notebooks": notebooks, "site": site}}
    (root / ".skore").write_text(json.dumps(payload) + "\n", encoding="utf-8")


def test_notebooks_policy_off(tmp_path: Path) -> None:
    name = "baseline"
    _touch(tmp_path / "experiments" / f"{name}.py")
    _touch(tmp_path / "scratch" / "results" / name / "report.html")
    unset = loop_notebooks(tmp_path, name)
    assert unset["action"] == "skip"
    assert unset["reason"] == "policy_off"
    assert unset["sources"] == []
    _policy(tmp_path, notebooks=False, site=True)
    off = loop_notebooks(tmp_path, name)
    assert off["action"] == "skip"
    assert off["reason"] == "policy_off"
    assert off["html"] is True


def test_notebooks_not_evaluated(tmp_path: Path) -> None:
    name = "baseline"
    _policy(tmp_path, notebooks=True, site=True)
    _touch(tmp_path / "experiments" / f"{name}.py")
    payload = loop_notebooks(tmp_path, name)
    assert payload["action"] == "skip"
    assert payload["reason"] == "not_evaluated"
    assert payload["sources"] == []


def test_notebooks_experiment_only(tmp_path: Path) -> None:
    name = "baseline"
    _policy(tmp_path, notebooks=True, site=False)
    _touch(tmp_path / "experiments" / f"{name}.py")
    _touch(tmp_path / "scratch" / "results" / name / "report.html")
    missing = loop_notebooks(tmp_path, name)
    assert missing["action"] == "convert"
    assert missing["reason"] == "notebook_missing"
    assert missing["html"] is False
    assert missing["sources"] == [f"experiments/{name}.py"]
    _touch(tmp_path / "experiments" / f"{name}.ipynb")
    present = loop_notebooks(tmp_path, name)
    assert present["action"] == "skip"
    assert present["reason"] == "already_present"


def test_notebooks_changed_source_requires_conversion(tmp_path: Path) -> None:
    """A source fingerprint prevents an existing stale notebook from passing."""
    name = "baseline"
    _policy(tmp_path, notebooks=True, site=False)
    source = tmp_path / "experiments" / f"{name}.py"
    _touch(source, "# %%\n1\n")
    _touch(tmp_path / "scratch" / "results" / name / "report.html")
    fingerprint = hashlib.sha256(source.read_bytes()).hexdigest()
    notebook = {
        "metadata": {"skore_skills": {"source_sha256": fingerprint}},
        "cells": [],
    }
    _touch(
        tmp_path / "experiments" / f"{name}.ipynb",
        json.dumps(notebook),
    )
    assert loop_notebooks(tmp_path, name)["reason"] == "already_present"
    source.write_text("# %%\n2\n", encoding="utf-8")
    stale = loop_notebooks(tmp_path, name)
    assert stale["action"] == "convert"
    assert stale["sources"] == [f"experiments/{name}.py"]


def test_notebooks_without_fingerprint_use_mtime(tmp_path: Path) -> None:
    """A readable notebook with no fingerprint is current when it is newer."""
    name = "baseline"
    _policy(tmp_path, notebooks=True, site=False)
    source = tmp_path / "experiments" / f"{name}.py"
    _touch(source, "# %%\n1\n")
    _touch(tmp_path / "scratch" / "results" / name / "report.html")
    _touch(
        tmp_path / "experiments" / f"{name}.ipynb",
        json.dumps({"cells": []}),
    )
    assert loop_notebooks(tmp_path, name)["reason"] == "already_present"


def test_notebooks_experiment_and_audit_require_html(tmp_path: Path) -> None:
    name = "baseline"
    _policy(tmp_path, notebooks=True, site=True)
    _touch(tmp_path / "experiments" / f"{name}.py")
    _touch(tmp_path / "audit" / f"{name}.py")
    _touch(tmp_path / "scratch" / "results" / name / "report.html")
    both = loop_notebooks(tmp_path, name)
    assert both["html"] is True
    assert both["sources"] == [
        f"experiments/{name}.py",
        f"audit/{name}.py",
    ]
    _touch(tmp_path / "experiments" / f"{name}.ipynb")
    _touch(tmp_path / "audit" / f"{name}.ipynb")
    html_missing = loop_notebooks(tmp_path, name)
    assert html_missing["action"] == "convert"
    assert html_missing["sources"] == both["sources"]
    _touch(tmp_path / "experiments" / f"{name}.nb.html")
    _touch(tmp_path / "audit" / f"{name}.nb.html")
    done = loop_notebooks(tmp_path, name)
    assert done["action"] == "skip"
    assert done["reason"] == "already_present"
    assert done["sources"] == []


def test_cli_notebooks(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)
    name = "baseline"
    _policy(tmp_path, notebooks=True, site=True)
    _touch(tmp_path / "experiments" / f"{name}.py")
    _touch(tmp_path / "scratch" / "results" / name / "report.html")
    due = CliRunner().invoke(cli, ["loop", "notebooks", "--name", name])
    assert due.exit_code == 0
    payload = json.loads(due.output)
    assert payload["action"] == "convert"
    assert payload["sources"] == [f"experiments/{name}.py"]
    no_name = CliRunner().invoke(cli, ["loop", "notebooks"])
    assert no_name.exit_code == 2
