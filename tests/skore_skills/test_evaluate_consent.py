"""Tests for ``skore-skills evaluate consent``."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
import skore.agent
from click.testing import CliRunner
from sklearn.datasets import make_regression
from sklearn.dummy import DummyRegressor

from skore_skills.cli import cli
from skore_skills.evaluate_consent import evaluate_consent
from tests.skore_skills.conftest import configure_local_project


def _write(path: Path, text: str = "") -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _smoke(root: Path, name: str) -> None:
    _write(root / "tests" / "smoke" / f"test_{name}.py", "def test_ok():\n    pass\n")


def _notes() -> str:
    return (
        "# new-model\n\n"
        "## Question / hypothesis\n\n"
        "Does the new model beat the baseline?\n\n"
        "## Status\n\n"
        "- **Approved by user on:** 2026-10-06\n"
    )


def test_first_eval_asks_for_backlog_experiment_with_notes(tmp_path: Path) -> None:
    name = "new-model"
    _smoke(tmp_path, name)
    project = configure_local_project(tmp_path)
    exp = skore.agent.create_experiment(
        project,
        name,
        "Does the new model beat the baseline?",
        status="backlog",
        notes=_notes(),
    )

    payload = evaluate_consent(tmp_path, name)

    assert payload == {
        "name": name,
        "action": "ask",
        "reason": "first_eval",
        "version": exp.version,
        "choices": ["evaluate", "modify", "stop"],
        "context": {
            "name": name,
            "question": "Does the new model beat the baseline?",
            "experiment": f"experiments/{name}.py",
            "smoke": f"tests/smoke/test_{name}.py",
            "status": "backlog",
        },
    }


def test_history_experiment_is_stop_already_evaluated(tmp_path: Path) -> None:
    name = "baseline"
    _smoke(tmp_path, name)
    project = configure_local_project(tmp_path)
    exp = skore.agent.create_experiment(
        project, name, "Baseline check", status="backlog", notes=_notes()
    )
    X, y = make_regression(n_samples=30, n_features=2, random_state=0)
    exp.run(DummyRegressor(), X, y, splitter=0.2)

    payload = evaluate_consent(tmp_path, name)

    assert payload == {
        "name": name,
        "action": "stop",
        "reason": "already_evaluated",
    }


def test_abandoned_experiment_is_stop(tmp_path: Path) -> None:
    name = "dropped"
    _smoke(tmp_path, name)
    project = configure_local_project(tmp_path)
    exp = skore.agent.create_experiment(
        project, name, "Try drop", status="backlog", notes=_notes()
    )
    exp.start().abandon("too slow")

    payload = evaluate_consent(tmp_path, name)

    assert payload == {
        "name": name,
        "action": "stop",
        "reason": "abandoned",
    }


def test_aside_experiment_is_stop(tmp_path: Path) -> None:
    name = "idea-only"
    _smoke(tmp_path, name)
    project = configure_local_project(tmp_path)
    skore.agent.create_experiment(
        project, name, "Idea?", status="aside", notes=_notes()
    )

    assert evaluate_consent(tmp_path, name) == {
        "name": name,
        "action": "stop",
        "reason": "aside",
    }


def test_missing_smoke_is_stop(tmp_path: Path) -> None:
    project = configure_local_project(tmp_path)
    skore.agent.create_experiment(
        project, "new-model", "Question?", status="backlog", notes=_notes()
    )

    payload = evaluate_consent(tmp_path, "new-model")

    assert payload == {
        "name": "new-model",
        "action": "stop",
        "reason": "smoke_missing",
    }


def test_missing_experiment_or_notes_is_stop(tmp_path: Path) -> None:
    name = "unlisted"
    _smoke(tmp_path, name)
    configure_local_project(tmp_path)

    payload = evaluate_consent(tmp_path, name)

    assert payload == {
        "name": name,
        "action": "stop",
        "reason": "missing_design",
    }


def test_empty_name_raises() -> None:
    with pytest.raises(ValueError, match="name is required"):
        evaluate_consent(Path("."), "  ")


def test_cli_prints_json(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    name = "new-model"
    _smoke(tmp_path, name)
    project = configure_local_project(tmp_path)
    skore.agent.create_experiment(
        project, name, "Question?", status="backlog", notes=_notes()
    )
    monkeypatch.chdir(tmp_path)

    result = CliRunner().invoke(cli, ["evaluate", "consent", "--name", name])

    assert result.exit_code == 0, result.output
    assert json.loads(result.output)["action"] == "ask"


def test_cli_requires_name() -> None:
    result = CliRunner().invoke(cli, ["evaluate", "consent"])

    assert result.exit_code == 2
    assert "Missing option" in result.output


def test_cli_rejects_blank_name(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A blank name is a usage error."""
    monkeypatch.chdir(tmp_path)
    result = CliRunner().invoke(cli, ["evaluate", "consent", "--name", "  "])
    assert result.exit_code != 0
    assert "name is required" in result.output
