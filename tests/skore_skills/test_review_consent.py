"""Tests for ``skore-skills review consent``."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from click.testing import CliRunner

from skore_skills.cli import cli
from skore_skills.review_consent import review_consent


def _write(path: Path, text: str = "x") -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def test_missing_report_stops(tmp_path: Path) -> None:
    payload = review_consent(tmp_path, "baseline")

    assert payload == {
        "name": "baseline",
        "action": "stop",
        "reason": "report_html_missing",
    }


def test_missing_digest_audits(tmp_path: Path) -> None:
    name = "baseline"
    _write(tmp_path / "scratch" / "results" / name / "report.html")

    payload = review_consent(tmp_path, name)

    assert payload == {
        "name": name,
        "action": "audit",
        "reason": "digest_missing",
    }
    assert "choices" not in payload


def test_existing_digest_proceeds(tmp_path: Path) -> None:
    name = "baseline"
    _write(tmp_path / "scratch" / "results" / name / "report.html")
    _write(tmp_path / "scratch" / "audit" / name / "audit.md", "## Checks summary\n")

    payload = review_consent(tmp_path, name)

    assert payload == {
        "name": name,
        "action": "proceed",
        "reason": "digest_present",
    }
    assert "choices" not in payload


def test_empty_name_raises() -> None:
    with pytest.raises(ValueError, match="name is required"):
        review_consent(Path("."), "  ")


def test_cli_prints_json(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    name = "baseline"
    _write(tmp_path / "scratch" / "results" / name / "report.html")
    monkeypatch.chdir(tmp_path)

    result = CliRunner().invoke(cli, ["review", "consent", "--name", name])

    assert result.exit_code == 0, result.output
    assert json.loads(result.output)["action"] == "audit"


def test_cli_requires_name() -> None:
    result = CliRunner().invoke(cli, ["review", "consent"])

    assert result.exit_code != 0


def test_cli_rejects_blank_name(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A blank name is a usage error, not an audit."""
    monkeypatch.chdir(tmp_path)
    result = CliRunner().invoke(cli, ["review", "consent", "--name", "  "])
    assert result.exit_code != 0
    assert "name is required" in result.output
