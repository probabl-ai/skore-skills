"""Tests for ``skore-skills review choices``."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from click.testing import CliRunner

from skore_skills.cli import cli
from skore_skills.frame import frame_set
from skore_skills.installed_skills import SIDECAR
from skore_skills.policy import set_policy_value
from skore_skills.review_choices import review_choices
from tests.skore_skills.conftest import configure_local_project

_OWNERS = (
    "sync-ml-reports",
    "export-ml-project",
    "setup-git",
    "setup-python-env",
    "explore-ml-data",
    "frame-ml-problem",
)


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _install(root: Path, *names: str) -> None:
    target = root / ".agents" / "skills"
    skills = [{"id": name} for name in names]
    _write(
        target / ".catalog.json",
        json.dumps({"skills": skills}) + "\n",
    )
    for name in names:
        _write(target / name / SIDECAR, json.dumps({"id": name}) + "\n")


def _isolate_home(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    home = tmp_path / "isolated-home"
    home.mkdir()
    monkeypatch.setattr("skore_skills.installed_skills.Path.home", lambda: home)


def _seed_decisions(root: Path, **overrides: str | None) -> None:
    project = configure_local_project(root)
    version = int(project.journal()["modelling_decisions"]["version"])
    values: dict[str, str | None] = {
        "prediction_goal": "point_predictions",
        "deployment": "iid",
        "known_at_predict": "n/a",
        "metric_role": "point_error",
        "metric": "MAE",
        "baseline": "dummy",
        "baseline_note": "global mean",
        "folds": "5",
    }
    values.update(overrides)
    _payload, code = frame_set(root, values, version=version)
    assert code == 0


def _ids(rows: object) -> list[str]:
    assert isinstance(rows, list)
    return [row["id"] for row in rows]


def test_review_choices_board_filters_rows(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Installed owners are offered; inapplicable framing cells are not."""
    _isolate_home(tmp_path, monkeypatch)
    _install(tmp_path, *_OWNERS)
    _write(tmp_path / "data_analysis" / "data_analysis.md", "# report\n")
    _seed_decisions(tmp_path)
    set_policy_value(tmp_path, "package", "load_forecast")
    set_policy_value(tmp_path, "notebooks", "true")
    set_policy_value(tmp_path, "site", "false")
    set_policy_value(tmp_path, "env_manager", "pixi")
    set_policy_value(tmp_path, "git.autocommit", "on")
    set_policy_value(tmp_path, "env.managed", "true")

    payload = review_choices(tmp_path)

    assert _ids(payload["read_only"]) == [
        "package",
        "env_manager",
        "tabular",
        "loop",
    ]
    assert payload["read_only"][0]["value"] == "load_forecast"
    assert _ids(payload["changeable"]) == [
        "skore_mode",
        "notebooks_site",
        "git_autocommit",
        "env_managed",
        "data_analysis",
    ]
    analysis = payload["changeable"][-1]
    assert analysis["action"] == "rerun"
    assert analysis["skill"] == "explore-ml-data"
    assert "horizon" not in _ids(payload["framing"])
    assert "metric" in _ids(payload["framing"])
    assert payload["framing_reason"] is None


def test_unset_mode_and_missing_frame_are_not_offered(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """An unset destination and a missing frame stay off the menu."""
    _isolate_home(tmp_path, monkeypatch)
    _install(tmp_path, "sync-ml-reports")

    payload = review_choices(tmp_path)

    assert "skore_mode" not in _ids(payload["changeable"])
    skipped = {row["id"]: row for row in payload["not_offered"]}
    assert "not chosen yet" in skipped["skore_mode"]["reason"]
    assert payload["framing"] == []
    assert payload["framing_reason"] == "not framed yet"


def test_one_fold_stays_on_the_board(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A fold count of 1 is a row the user can reopen."""
    _isolate_home(tmp_path, monkeypatch)
    _install(tmp_path, "frame-ml-problem")
    _seed_decisions(tmp_path, folds="1")

    payload = review_choices(tmp_path)

    assert "folds" in _ids(payload["framing"])
    assert "metric" in _ids(payload["framing"])


def test_horizon_list_stays_one_row(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A horizon list stays one framing row."""
    _isolate_home(tmp_path, monkeypatch)
    _install(tmp_path, "frame-ml-problem")
    _seed_decisions(
        tmp_path,
        deployment="time",
        horizon="1 hour, 24 hour",
        gap="0 hour",
        time_role="sort_key",
        baseline="seasonal_naive",
        baseline_note="last week",
    )

    payload = review_choices(tmp_path)
    framing = {row["id"]: row for row in payload["framing"]}

    assert framing["horizon"]["value"] == "1 hour, 24 hour"
    assert framing["baseline"]["value"] == "seasonal_naive"


def test_recorded_mode_without_sync_is_not_offered(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A stored destination is not changeable when its skill is absent."""
    _isolate_home(tmp_path, monkeypatch)
    _write(
        tmp_path / ".skore",
        json.dumps({"workspace": {"skore_mode": "hub"}}) + "\n",
    )

    payload = review_choices(tmp_path)

    assert "skore_mode" not in _ids(payload["changeable"])
    skipped = {row["id"]: row for row in payload["not_offered"]}
    assert skipped["skore_mode"]["reason"] == "sync-ml-reports is not installed"


def test_framing_rows_skip_non_text_values() -> None:
    """A non-text cell (including None) is not a row the user can reopen."""
    from skore_skills.review_choices import _framing_rows

    rows = _framing_rows(
        {
            "deployment": "iid",
            "horizon": None,
            "metric": 1,
            "folds": "5",
        }
    )

    assert "horizon" not in _ids(rows)
    assert "metric" not in _ids(rows)
    assert "folds" in _ids(rows)


def test_review_choices_cli_bad_argv_and_directory_policy(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Unknown argv fails, and a ``.skore`` directory is a usage error."""
    _isolate_home(tmp_path, monkeypatch)
    monkeypatch.chdir(tmp_path)
    unknown = CliRunner().invoke(cli, ["review", "choices", "--name", "baseline"])
    assert unknown.exit_code != 0

    (tmp_path / ".skore").mkdir()
    failed = CliRunner().invoke(cli, ["review", "choices"])
    assert failed.exit_code != 0
    assert ".skore is a directory" in failed.output
