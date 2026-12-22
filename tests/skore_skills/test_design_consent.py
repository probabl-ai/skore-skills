"""Tests for ``skore-skills design consent`` and ``design approve``."""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path
from typing import Any

import pytest
import skore.agent
from click.testing import CliRunner

from skore_skills.cli import cli
from skore_skills.design_consent import design_approve, design_consent
from tests.skore_skills.conftest import configure_local_project


def _notes(*, approved: str = "n/a") -> str:
    return (
        "# new-model\n\n"
        "## Question / hypothesis\n\n"
        "Does a richer feature set beat the baseline?\n\n"
        "## Method\n\n"
        "- **Files touched:** `src/pkg/features.py`\n"
        "- **Change versus baseline:** add rolling aggregates\n\n"
        "## Risks / things that could invalidate the result\n\n"
        "- the rolling window may leak future rows\n\n"
        "## Status\n\n"
        f"- **Approved by user on:** {approved}\n"
    )


def _create(
    root: Path,
    name: str,
    *,
    notes: str | None = None,
    status: str = "backlog",
) -> Any:
    project = configure_local_project(root)
    return skore.agent.create_experiment(
        project,
        name,
        "Does a richer feature set beat the baseline?",
        status=status,  # type: ignore[arg-type]
        notes=notes,
    )


def test_unapproved_backlog_asks_for_approval(tmp_path: Path) -> None:
    name = "new-model"
    exp = _create(tmp_path, name, notes=_notes())

    payload = design_consent(tmp_path, name)

    assert payload == {
        "name": name,
        "action": "ask",
        "reason": "first_approval",
        "version": exp.version,
        "choices": ["approve", "modify", "stop"],
        "context": {
            "name": name,
            "question": "Does a richer feature set beat the baseline?",
            "source": "",
            "files_touched": "`src/pkg/features.py`",
            "change": "add rolling aggregates",
            "risks": ["the rolling window may leak future rows"],
        },
    }


def test_approved_is_proceed(tmp_path: Path) -> None:
    name = "baseline"
    _create(tmp_path, name, notes=_notes(approved="2026-10-06"))

    payload = design_consent(tmp_path, name)

    assert payload == {
        "name": name,
        "action": "proceed",
        "reason": "approved",
    }
    assert "choices" not in payload
    assert "context" not in payload


def test_ask_context_is_empty_on_an_unpopulated_note(tmp_path: Path) -> None:
    name = "shell"
    _create(
        tmp_path,
        name,
        notes=(
            "## Question / hypothesis\n\n<!-- One sentence. -->\n\n"
            "## Status\n\n- **Approved by user on:** <date or n/a>\n"
        ),
    )

    payload = design_consent(tmp_path, name)

    assert payload["action"] == "ask"
    assert payload["context"] == {
        "name": name,
        "question": "",
        "source": "",
        "files_touched": "",
        "change": "",
        "risks": [],
    }


def test_unapproved_running_asks_for_approval(tmp_path: Path) -> None:
    name = "active-run"
    exp = _create(tmp_path, name, notes=_notes())
    started = exp.start()

    payload = design_consent(tmp_path, name)

    assert payload["action"] == "ask"
    assert payload["reason"] == "first_approval"
    assert payload["version"] == started.version


def test_approved_running_is_proceed(tmp_path: Path) -> None:
    name = "active-run"
    exp = _create(tmp_path, name, notes=_notes(approved="2026-10-06"))
    exp.start()

    assert design_consent(tmp_path, name) == {
        "name": name,
        "action": "proceed",
        "reason": "approved",
    }


def test_history_is_proceed(tmp_path: Path) -> None:
    name = "finished"
    exp = _create(tmp_path, name, notes=_notes())
    running = exp.start()
    running._project._update_experiment({**running._record, "status": "history"})

    payload = design_consent(tmp_path, name)

    assert payload["action"] == "proceed"
    assert payload["reason"] == "history"


def test_missing_design_is_stop(tmp_path: Path) -> None:
    configure_local_project(tmp_path)
    payload = design_consent(tmp_path, "missing")

    assert payload == {
        "name": "missing",
        "action": "stop",
        "reason": "missing_design",
    }


def test_idea_notes_without_approval_line_are_stop(tmp_path: Path) -> None:
    _create(tmp_path, "idea", notes="Why now: the user asked to scale columns.")

    assert design_consent(tmp_path, "idea") == {
        "name": "idea",
        "action": "stop",
        "reason": "missing_design",
    }


def test_experiment_without_notes_is_stop(tmp_path: Path) -> None:
    _create(tmp_path, "no-notes", notes=None)

    payload = design_consent(tmp_path, "no-notes")

    assert payload == {
        "name": "no-notes",
        "action": "stop",
        "reason": "missing_design",
    }


def test_abandoned_and_discarded_are_stop(tmp_path: Path) -> None:
    exp = _create(tmp_path, "old", notes=_notes())
    exp.start().abandon("paper's required dep was non-trivial")
    assert design_consent(tmp_path, "old") == {
        "name": "old",
        "action": "stop",
        "reason": "abandoned",
    }

    disc = _create(tmp_path, "dropped", notes=_notes(), status="aside")
    assert design_consent(tmp_path, "dropped") == {
        "name": "dropped",
        "action": "stop",
        "reason": "aside",
    }
    disc.decide("discarded")
    assert design_consent(tmp_path, "dropped") == {
        "name": "dropped",
        "action": "stop",
        "reason": "discarded",
    }


def test_empty_name_raises() -> None:
    with pytest.raises(ValueError, match="name is required"):
        design_consent(Path("."), "  ")


def test_cli_prints_json(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    name = "new-model"
    _create(tmp_path, name, notes=_notes())
    monkeypatch.chdir(tmp_path)

    result = CliRunner().invoke(cli, ["design", "consent", "--name", name])

    assert result.exit_code == 0, result.output
    assert json.loads(result.output)["action"] == "ask"


def test_cli_requires_name() -> None:
    result = CliRunner().invoke(cli, ["design", "consent"])

    assert result.exit_code == 2
    assert "Missing option" in result.output


def test_cli_rejects_blank_name(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A blank name is a usage error."""
    monkeypatch.chdir(tmp_path)
    result = CliRunner().invoke(cli, ["design", "consent", "--name", "  "])
    assert result.exit_code != 0
    assert "name is required" in result.output


def test_design_approve_stamps_today(tmp_path: Path) -> None:
    """An unapproved experiment records approval with the injected date."""
    name = "new-model"
    exp = _create(tmp_path, name, notes=_notes())

    payload, code = design_approve(
        tmp_path, name, version=exp.version, today=date(2026, 10, 6)
    )

    assert code == 0
    assert payload == {
        "action": "approved",
        "name": name,
        "approved_on": "2026-10-06",
        "version": exp.version + 1,
    }
    assert design_consent(tmp_path, name)["action"] == "proceed"


def test_design_approve_detects_stale_version(tmp_path: Path) -> None:
    """Passing a stale version returns a conflict instead of overwriting."""
    name = "new-model"
    exp = _create(tmp_path, name, notes=_notes())
    updated = exp.update_notes(_notes() + "\nExtra edit.\n")

    payload, code = design_approve(
        tmp_path, name, version=exp.version, today=date(2026, 10, 6)
    )

    assert code == 1
    assert payload["action"] == "conflict"
    assert payload["reason"] == "stale_version"
    assert payload["status"] == "backlog"
    assert payload["current_version"] == updated.version


def test_design_approve_detects_concurrent_abandon_as_conflict(tmp_path: Path) -> None:
    """Abandoning concurrently returns a conflict instead of ValueError."""
    name = "dropped-model"
    started = _create(tmp_path, name, notes=_notes()).start()
    abandoned = started.abandon("out of budget")

    payload, code = design_approve(
        tmp_path, name, version=started.version, today=date(2026, 10, 6)
    )

    assert code == 1
    assert payload["action"] == "conflict"
    assert payload["reason"] == "stale_version"
    assert payload["status"] == "abandoned"
    assert payload["current_version"] == abandoned.version


def test_design_approve_refuses_already_approved_or_frozen(tmp_path: Path) -> None:
    exp_done = _create(tmp_path, "done-one", notes=_notes(approved="2026-09-01"))
    with pytest.raises(ValueError, match="already approved"):
        design_approve(
            tmp_path, "done-one", version=exp_done.version, today=date(2026, 10, 6)
        )

    exp = _create(tmp_path, "frozen-one", notes=_notes(), status="aside")
    with pytest.raises(ValueError, match="experiment status is aside"):
        design_approve(
            tmp_path, "frozen-one", version=exp.version, today=date(2026, 10, 6)
        )
    assert exp.status == "aside"


def test_design_approve_accepts_a_started_row(tmp_path: Path) -> None:
    name = "claimed"
    started = _create(tmp_path, name, notes=_notes()).start()

    payload, code = design_approve(
        tmp_path, name, version=started.version, today=date(2026, 10, 6)
    )

    assert code == 0
    assert payload["action"] == "approved"
    assert design_consent(tmp_path, name)["reason"] == "approved"


def test_design_approve_requires_notes_and_line(tmp_path: Path) -> None:
    configure_local_project(tmp_path)
    with pytest.raises(ValueError, match="design notes are missing"):
        design_approve(tmp_path, "missing", version=1, today=date(2026, 10, 6))

    no_line = _create(tmp_path, "no-line", notes="# no-line\n\n## Status\n")
    with pytest.raises(ValueError, match="missing Approved by user on"):
        design_approve(
            tmp_path, "no-line", version=no_line.version, today=date(2026, 10, 6)
        )


def test_design_approve_rejects_blank_name() -> None:
    with pytest.raises(ValueError, match="name is required"):
        design_approve(Path("."), "  ", version=1)


def test_design_approve_cli_prints_json(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    name = "new-model"
    exp = _create(tmp_path, name, notes=_notes())
    monkeypatch.chdir(tmp_path)

    result = CliRunner().invoke(
        cli, ["design", "approve", "--name", name, "--version", str(exp.version)]
    )

    assert result.exit_code == 0, result.output
    payload = json.loads(result.output)
    assert payload["action"] == "approved"
    assert payload["approved_on"] == date.today().isoformat()


def test_design_approve_cli_requires_name() -> None:
    result = CliRunner().invoke(cli, ["design", "approve"])

    assert result.exit_code == 2
    assert "Missing option" in result.output


def test_design_approve_cli_rejects_blank_name(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)
    result = CliRunner().invoke(
        cli, ["design", "approve", "--name", "  ", "--version", "1"]
    )
    assert result.exit_code != 0
    assert "name is required" in result.output


def test_design_approve_cli_requires_version() -> None:
    result = CliRunner().invoke(cli, ["design", "approve", "--name", "x"])

    assert result.exit_code == 2
    assert "--version" in result.output


@pytest.mark.parametrize(
    "value", ["pending", "TBD", "no", "-", "N/A.", "2026-13-45", "20261006"]
)
def test_only_an_iso_date_counts_as_approval(tmp_path: Path, value: str) -> None:
    name = "new-model"
    exp = _create(tmp_path, name, notes=_notes(approved=value))

    assert design_consent(tmp_path, name)["reason"] == "first_approval"

    payload, code = design_approve(
        tmp_path, name, version=exp.version, today=date(2026, 12, 22)
    )
    assert code == 0, payload
    assert design_consent(tmp_path, name)["reason"] == "approved"
