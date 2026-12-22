"""Tests for ``skore-skills eda stamp``."""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import pytest
from click.testing import CliRunner

from skore_skills.cli import cli
from skore_skills.eda import eda_stamp
from skore_skills.policy import load_policy
from skore_skills.workspace import data_analysis_state


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def test_eda_stamp_skipped_writes_policy(tmp_path: Path) -> None:
    """``skipped`` records ``policy.data_analysis = 'skipped'`` in ``.skore``."""
    payload = eda_stamp(tmp_path, "skipped", today=date(2026, 10, 6))

    assert payload == {
        "action": "stamped",
        "status": "skipped",
        "recorded_on": "2026-10-06",
    }
    assert load_policy(tmp_path)["data_analysis"] == "skipped"
    assert data_analysis_state(tmp_path) == "skipped"


def test_eda_stamp_done_clears_skip_flag(tmp_path: Path) -> None:
    """``done`` clears a previously recorded ``skipped`` flag."""
    eda_stamp(tmp_path, "skipped", today=date(2026, 10, 5))

    payload = eda_stamp(tmp_path, "done", today=date(2026, 10, 6))

    assert payload == {
        "action": "stamped",
        "status": "done",
        "recorded_on": "2026-10-06",
    }
    assert load_policy(tmp_path)["data_analysis"] is None


def test_eda_stamp_skipped_refuses_a_present_analysis(tmp_path: Path) -> None:
    """A written analysis cannot be marked skipped."""
    _write(tmp_path / "data_analysis" / "data_analysis.md", "# report\n")

    with pytest.raises(ValueError, match="data analysis is present"):
        eda_stamp(tmp_path, "skipped", today=date(2026, 10, 6))

    assert load_policy(tmp_path)["data_analysis"] is None


def test_eda_stamp_rejects_an_unknown_status(tmp_path: Path) -> None:
    """Only done and skipped are status values."""
    with pytest.raises(ValueError, match="status must be done or skipped"):
        eda_stamp(tmp_path, "maybe", today=date(2026, 10, 6))


def test_eda_stamp_cli_prints_json(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The CLI stamps Status in ``.skore`` and prints JSON."""
    monkeypatch.chdir(tmp_path)

    result = CliRunner().invoke(cli, ["eda", "stamp", "--status", "skipped"])

    assert result.exit_code == 0, result.output
    payload = json.loads(result.output)
    assert payload["status"] == "skipped"
    assert payload["recorded_on"] == date.today().isoformat()
    assert load_policy(tmp_path)["data_analysis"] == "skipped"


def test_eda_stamp_cli_rejects_a_bad_status(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """An unknown --status is a usage error."""
    monkeypatch.chdir(tmp_path)

    result = CliRunner().invoke(cli, ["eda", "stamp", "--status", "maybe"])

    assert result.exit_code == 2


def test_eda_stamp_cli_refuses_present_analysis(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """``--status skipped`` errors when ``data_analysis.md`` exists."""
    _write(tmp_path / "data_analysis" / "data_analysis.md", "# report\n")
    monkeypatch.chdir(tmp_path)

    result = CliRunner().invoke(cli, ["eda", "stamp", "--status", "skipped"])

    assert result.exit_code != 0
    assert "data analysis is present" in result.output


def test_eda_stamp_cli_requires_status() -> None:
    """Omitting --status is a usage error."""
    result = CliRunner().invoke(cli, ["eda", "stamp"])

    assert result.exit_code == 2
    assert "Missing option" in result.output
