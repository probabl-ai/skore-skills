"""Tests for ``skore-skills model choices``."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import skore.agent
from click.testing import CliRunner

from skore_skills.cli import cli
from skore_skills.frame import frame_set
from skore_skills.model_choices import model_choices
from skore_skills.policy import set_policy_value
from tests.skore_skills.conftest import configure_local_project


def _write(path: Path, text: str = "") -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _ids(payload: dict[str, object]) -> list[str]:
    choices = payload["choices"]
    assert isinstance(choices, list)
    return [choice["id"] for choice in choices]


def _lock(
    root: Path,
    *,
    deployment: str = "iid",
    baseline: str = "dummy",
    note: str = "global mean",
) -> Any:
    project = configure_local_project(root)
    version = int(project.journal()["modelling_decisions"]["version"])
    updates: dict[str, str | None] = {
        "prediction_goal": "point_predictions",
        "deployment": deployment,
        "known_at_predict": "n/a",
        "metric_role": "point_error",
        "metric": "MAE",
        "baseline": baseline,
        "baseline_note": note,
        "folds": "5",
    }
    if deployment == "time":
        updates.update({"horizon": "7 day", "gap": "0 day", "time_role": "sort_key"})
    _payload, code = frame_set(root, updates, version=version)
    assert code == 0
    return project


def test_unlocked_modeling_decisions_stop(tmp_path: Path) -> None:
    payload = model_choices(tmp_path)

    assert payload["action"] == "stop"
    assert payload["reason"] == "modeling_decisions_unlocked"
    assert payload["modeling_decisions"] == "missing"
    assert "choices" not in payload


def test_first_model_choice_is_the_locked_baseline(tmp_path: Path) -> None:
    _lock(tmp_path, deployment="time", baseline="seasonal_naive", note="last week")

    payload = model_choices(tmp_path)

    assert _ids(payload) == ["baseline", "discuss"]
    assert payload["choices"][0]["reason"] == (
        "locked baseline is seasonal_naive: last week"
    )
    assert payload["model_names"] == []
    assert payload["data_analysis"] == "missing"
    assert payload["backlog"] == []
    assert payload["ideas"] == []


def test_experiment_script_counts_as_a_prior_model(tmp_path: Path) -> None:
    _lock(tmp_path)
    _write(tmp_path / "experiments" / "baseline.py", "# model\n")
    _write(tmp_path / "experiments" / "__init__.py")

    payload = model_choices(tmp_path)

    assert _ids(payload) == ["discuss"]
    assert payload["model_names"] == ["baseline"]


def test_running_or_abandoned_experiment_counts_as_prior_model(tmp_path: Path) -> None:
    project = _lock(tmp_path)
    exp = skore.agent.create_experiment(project, "old", "baseline", status="backlog")
    exp.start().abandon("superseded")
    skore.agent.create_experiment(project, "planned", "next", status="backlog")

    payload = model_choices(tmp_path)

    assert _ids(payload) == ["backlog", "discuss"]
    assert payload["model_names"] == ["old"]


def test_unapproved_design_in_backlog_is_pending_and_hides_baseline(
    tmp_path: Path,
) -> None:
    project = _lock(tmp_path)
    skore.agent.create_experiment(
        project,
        "baseline",
        "How good is the dummy?",
        status="backlog",
        notes="# baseline\n\n## Status\n\n- **Approved by user on:** <date or n/a>\n",
    )
    skore.agent.create_experiment(
        project,
        "shaped-idea",
        "An idea with no design template",
        status="backlog",
        notes="# shaped-idea\n\nWhy now: because.\n",
    )

    payload = model_choices(tmp_path)

    assert [row["name"] for row in payload["pending_design"]] == ["baseline"]
    assert "baseline" not in _ids(payload)
    assert _ids(payload) == ["backlog", "discuss"]


def test_approved_or_absent_design_is_not_pending(tmp_path: Path) -> None:
    project = _lock(tmp_path)
    skore.agent.create_experiment(
        project,
        "approved-one",
        "q",
        status="backlog",
        notes="## Status\n\n- **Approved by user on:** 2026-10-06\n",
    )

    payload = model_choices(tmp_path)

    assert payload["pending_design"] == []
    assert [row["name"] for row in payload["approved_unbuilt"]] == ["approved-one"]
    assert "baseline" not in _ids(payload)

    _write(tmp_path / "experiments" / "approved-one.py")
    assert model_choices(tmp_path)["approved_unbuilt"] == []


def test_a_backlog_row_named_baseline_hides_the_baseline_choice(
    tmp_path: Path,
) -> None:
    project = _lock(tmp_path)
    skore.agent.create_experiment(
        project, "baseline", "q", status="backlog", notes="plain notes"
    )
    payload = model_choices(tmp_path)
    assert payload["approved_unbuilt"] == payload["pending_design"] == []
    assert "baseline" not in _ids(payload)

    # An aside idea with that name does not hide the choice.
    other = tmp_path / "other"
    other.mkdir()
    project2 = _lock(other)
    skore.agent.create_experiment(project2, "baseline", "q", status="aside")
    assert "baseline" in _ids(model_choices(other))


def test_present_eda_enables_proposal_but_skipped_does_not(tmp_path: Path) -> None:
    _lock(tmp_path)
    _write(tmp_path / "data_analysis" / "data_analysis.md", "# report\n")
    assert _ids(model_choices(tmp_path)) == [
        "baseline",
        "eda_proposal",
        "discuss",
    ]

    (tmp_path / "data_analysis" / "data_analysis.md").unlink()
    set_policy_value(tmp_path, "data_analysis", "skipped")
    assert _ids(model_choices(tmp_path)) == ["baseline", "discuss"]


def test_backlog_and_ideas_are_returned_from_project(tmp_path: Path) -> None:
    project = _lock(tmp_path)
    backlog_exp = skore.agent.create_experiment(
        project, "robust-scaling", "try robust scaling", status="backlog"
    )
    idea_exp = skore.agent.create_experiment(
        project, "target-encoding", "try target encoding", status="aside"
    )

    payload = model_choices(tmp_path)

    assert _ids(payload) == ["baseline", "backlog", "discuss"]
    assert payload["backlog"] == [
        {
            "id": backlog_exp.id,
            "name": "robust-scaling",
            "question": "try robust scaling",
            "status": "backlog",
            "source": "user",
            "version": 1,
        }
    ]
    assert payload["ideas"] == [
        {
            "id": idea_exp.id,
            "name": "target-encoding",
            "question": "try target encoding",
            "status": "aside",
            "source": "user",
            "version": 1,
        }
    ]


def test_cli_prints_json(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.chdir(tmp_path)

    result = CliRunner().invoke(cli, ["model", "choices"])

    assert result.exit_code == 0, result.output
    payload = json.loads(result.output)
    assert payload["action"] == "stop"
    assert payload["reason"] == "modeling_decisions_unlocked"


def test_cli_rejects_unknown_model_subcommand() -> None:
    result = CliRunner().invoke(cli, ["model", "unknown"])

    assert result.exit_code == 2
    assert "No such command" in result.output
