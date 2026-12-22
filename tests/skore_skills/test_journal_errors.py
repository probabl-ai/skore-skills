"""Error and edge paths of the commands backed by the project journal."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import pytest
import skore
import skore.agent
from click.testing import CliRunner
from skore._exceptions import JournalConflictError
from skore._project.experiments import Experiment

from skore_skills import cli as cli_mod
from skore_skills import design_consent, frame, journal, site
from skore_skills import project as project_mod
from skore_skills.cli import cli
from skore_skills.gate_context import design_context
from skore_skills.model_choices import _project_facts
from skore_skills.policy import load_policy, set_policy_value
from skore_skills.review_choices import review_choices
from tests.skore_skills.conftest import configure_local_project

APPROVAL = "# x\n\n- **Approved by user on:** n/a\n"


def _raiser(exc: Exception):
    def raise_it(*args: Any, **kwargs: Any) -> Any:
        raise exc

    return raise_it


def _create(project: Any, name: str, **kwargs: Any) -> Any:
    return skore.agent.create_experiment(project, name, "Why?", **kwargs)


@pytest.mark.parametrize(
    ("argv", "module", "attribute", "error", "code"),
    [
        (["model", "choices"], "cli", "render_model_choices", ImportError, 1),
        (
            ["evaluate", "consent", "--name", "x"],
            "cli",
            "render_evaluate_consent",
            ImportError,
            1,
        ),
        (
            ["review", "choices"],
            "review_choices",
            "render_review_choices",
            ImportError,
            1,
        ),
        (
            ["review", "consent", "--name", "x"],
            "cli",
            "render_review_consent",
            ValueError,
            2,
        ),
        (["frame", "show"], "cli", "render_frame_show", ImportError, 1),
        (
            ["frame", "set", "--version", "0", "metric=MAE"],
            "frame",
            "render_frame_set",
            ImportError,
            1,
        ),
        (
            ["frame", "clear", "--cell", "metric", "--version", "0"],
            "frame",
            "render_frame_clear",
            ImportError,
            1,
        ),
        (
            ["design", "consent", "--name", "x"],
            "cli",
            "render_design_consent",
            ImportError,
            1,
        ),
        (
            ["design", "approve", "--name", "x", "--version", "1"],
            "design_consent",
            "render_design_approve",
            ImportError,
            1,
        ),
    ],
)
def test_cli_reports_library_errors(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    argv: list[str],
    module: str,
    attribute: str,
    error: type[Exception],
    code: int,
) -> None:
    monkeypatch.chdir(tmp_path)
    target = "skore_skills.cli" if module == "cli" else f"skore_skills.{module}"
    monkeypatch.setattr(f"{target}.{attribute}", _raiser(error("boom")))

    result = CliRunner().invoke(cli, argv)

    assert result.exit_code == code
    assert "boom" in result.output


@pytest.mark.parametrize("pair", ["metric", " =MAE"])
def test_frame_set_rejects_malformed_pairs(pair: str) -> None:
    result = CliRunner().invoke(cli, ["frame", "set", "--version", "0", pair])

    assert result.exit_code == 2


def test_reexec_only_when_configured_and_skore_missing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(project_mod, "skore_is_available", lambda: False)
    codes: list[int | None] = [None, 3]
    monkeypatch.setattr("skore_skills.env.reexec_in_dev", lambda root: codes.pop(0))

    cli_mod._reexec_if_skore_missing()  # no locator
    set_policy_value(tmp_path, "skore_mode", "hub")
    set_policy_value(tmp_path, "project.name", "p")
    set_policy_value(tmp_path, "project.workspace", "w")
    cli_mod._reexec_if_skore_missing()  # keeps running in-process
    with pytest.raises(SystemExit) as exit_info:
        cli_mod._reexec_if_skore_missing()
    assert exit_info.value.code == 3

    monkeypatch.setattr(project_mod, "project_locator", _raiser(ValueError("bad")))
    cli_mod._reexec_if_skore_missing()


def test_project_locator_and_open_edge_cases(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    with pytest.raises(ValueError, match="not configured"):
        project_mod.require_project(tmp_path)
    assert not project_mod.local_workspace_uninitialized(None)
    assert not project_mod.local_workspace_uninitialized({"mode": "hub"})

    set_policy_value(tmp_path, "skore_mode", "hub")
    set_policy_value(tmp_path, "project.name", "p")
    set_policy_value(tmp_path, "project.workspace", "w")
    with monkeypatch.context() as patch:
        patch.setattr(project_mod, "open_project", _raiser(RuntimeError("down")))
        with pytest.raises(project_mod.ProjectOpenError, match="API key"):
            project_mod.require_project(tmp_path)

    monkeypatch.setattr(project_mod, "skore_is_available", lambda: False)
    assert project_mod.try_open_project(tmp_path) is None
    with pytest.raises(ImportError, match="not installed"):
        project_mod.require_project(tmp_path)

    monkeypatch.setattr(
        project_mod,
        "load_policy",
        lambda root: {"skore_mode": "local", "project": None},
    )
    assert project_mod.project_locator(tmp_path) is None


def test_is_conflict_error_without_skore(monkeypatch: pytest.MonkeyPatch) -> None:
    error = JournalConflictError("stale")
    monkeypatch.setitem(sys.modules, "skore._exceptions", None)

    assert not project_mod.is_conflict_error(error)


def test_partial_project_section_keeps_defaults(tmp_path: Path) -> None:
    (tmp_path / ".skore").write_text(
        '{"workspace": {"project": {"name": "p"}}}', encoding="utf-8"
    )
    set_policy_value(tmp_path, "skore_mode", "local")

    assert load_policy(tmp_path)["project"]["host"] is None


def test_journal_writes_propagate_other_errors(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    configure_local_project(tmp_path)
    monkeypatch.setattr(skore.Project, "set_objective", _raiser(OSError("disk")))
    monkeypatch.setattr(skore.agent, "create_experiment", _raiser(OSError("disk")))

    with pytest.raises(OSError, match="disk"):
        journal.journal_set_objective(tmp_path, "text", 0)
    with pytest.raises(OSError, match="disk"):
        journal.experiment_create(tmp_path, "x", "Why?")
    with pytest.raises(ValueError, match="exactly one"):
        journal.experiment_update_notes(tmp_path, "x", version=1)


def test_context_conflict_returns_current_record(tmp_path: Path) -> None:
    configure_local_project(tmp_path).set_context("theirs", 0)

    payload, code = journal.journal_set_context(tmp_path, "mine", 0)

    assert code == 1
    assert payload["current"]["text"] == "theirs"


def test_duplicate_kind_and_template_without_question(tmp_path: Path) -> None:
    project = configure_local_project(tmp_path)
    assert journal._duplicate_conflict_kind(project, "x", None, None) == "unknown"

    _create(project, "first", source_id=None, check_code="SKD001")

    kind = journal._duplicate_conflict_kind
    assert kind(project, "x", None, "SKD001") == "check"
    assert kind(project, "x", None, "SKD002") == "unknown"
    assert "<one sentence" in journal.render_experiment_template("x")
    assert journal.experiment_list(tmp_path, status="aside")["experiments"]


def test_design_approve_refuses_unusable_notes(tmp_path: Path) -> None:
    project = configure_local_project(tmp_path)
    _create(project, "bare", status="backlog")
    _create(project, "idea", notes=APPROVAL)
    _create(project, "free", status="backlog", notes="prose")

    for name, message in [
        ("bare", "missing"),
        ("idea", "status is aside"),
        ("free", "missing Approved"),
    ]:
        with pytest.raises(ValueError, match=message):
            design_consent.design_approve(tmp_path, name, version=1)


def test_design_approve_handles_write_errors(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    project = configure_local_project(tmp_path)
    _create(project, "x", status="backlog", notes=APPROVAL)

    monkeypatch.setattr(
        Experiment, "update_notes", _raiser(JournalConflictError("stale"))
    )
    payload, code = design_consent.design_approve(tmp_path, "x", version=1)
    assert (code, payload["action"]) == (1, "conflict")

    monkeypatch.setattr(Experiment, "update_notes", _raiser(OSError("disk")))
    with pytest.raises(OSError, match="disk"):
        design_consent.design_approve(tmp_path, "x", version=1)


def test_design_context_without_usable_notes(tmp_path: Path) -> None:
    empty = design_context(tmp_path, "x")
    project = configure_local_project(tmp_path)

    assert design_context(tmp_path, "x") == empty
    _create(project, "x")
    assert design_context(tmp_path, "x") == empty
    assert design_context(tmp_path, "x", notes="  ") == empty


def test_frame_helpers_treat_null_as_unanswered(tmp_path: Path) -> None:
    rows = dict.fromkeys(frame._DECISION_KEYS, "")
    rows.update(prediction_goal="value", deployment="iid", horizon=None)

    assert frame._empty(None)
    assert frame._valid(tmp_path, "horizon", rows)
    assert frame._raw_rows(tmp_path)["prediction_goal"] == ""
    assert not frame._is_complete(tmp_path, {**rows, "prediction_goal": ""})


def test_frame_set_handles_nulls_and_write_errors(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    configure_local_project(tmp_path)

    payload, code = frame.frame_set(tmp_path, {"metric": None}, version=0)
    assert code == 0
    assert payload["values"]["metric"] == ""

    writer = "set_modelling_decisions"
    monkeypatch.setattr(skore.Project, writer, _raiser(JournalConflictError("x")))
    for call in (
        lambda: frame.frame_set(tmp_path, {"metric": "MAE"}, version=1),
        lambda: frame.frame_set(tmp_path, {"horizon": None}, version=1),
    ):
        assert call()[0]["action"] == "conflict"

    monkeypatch.setattr(skore.Project, writer, _raiser(OSError("disk")))
    with pytest.raises(OSError, match="disk"):
        frame.frame_set(tmp_path, {"metric": "MAE"}, version=1)


def test_frame_clear_handles_write_errors(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    project = configure_local_project(tmp_path)
    project.set_modelling_decisions({"prediction_goal": "value"}, 0)
    writer = "set_modelling_decisions"

    monkeypatch.setattr(skore.Project, writer, _raiser(JournalConflictError("x")))
    payload, code = frame.frame_clear(tmp_path, "prediction_goal", version=1)
    assert (code, payload["action"]) == (1, "conflict")

    monkeypatch.setattr(skore.Project, writer, _raiser(OSError("disk")))
    with pytest.raises(OSError, match="disk"):
        frame.frame_clear(tmp_path, "prediction_goal", version=1)


def test_project_facts_and_review_choices_skip_blank_values(tmp_path: Path) -> None:
    project = configure_local_project(tmp_path)
    project.set_modelling_decisions({"metric": " ", "deployment": "iid"}, 0)
    (tmp_path / "src" / "pkg").mkdir()

    assert _project_facts(tmp_path)
    assert review_choices(tmp_path)


def test_site_slugs_stay_unique_and_empty_journal_has_no_home(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    project = configure_local_project(tmp_path)
    _create(project, "a b", notes="# one")
    _create(project, "a:b", notes="# two")
    monkeypatch.setattr(skore._project.summary.Summary, "to_markdown", lambda s: "")

    home, pages = site._project_pages(tmp_path)

    assert home is None
    assert [page.dest_name for page in pages] == [
        "experiments/a-b.md",
        "experiments/a-b-2.md",
    ]
