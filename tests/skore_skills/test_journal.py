"""Tests for ``skore-skills journal`` and ``skore-skills experiment`` CLI commands."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from click.testing import CliRunner

from skore_skills.cli import cli
from skore_skills.journal import journal_show
from skore_skills.policy import set_policy_value
from tests.skore_skills.conftest import configure_local_project


def _current_version(runner: CliRunner, name: str) -> int:
    shown = runner.invoke(cli, ["experiment", "show", "--name", name])
    assert shown.exit_code == 0, shown.output
    return json.loads(shown.output)["experiment"]["version"]


def test_journal_show_does_not_initialize_local_workspace(tmp_path: Path) -> None:
    set_policy_value(tmp_path, "skore_mode", "local")
    set_policy_value(tmp_path, "project.name", "housing")

    payload = journal_show(tmp_path)

    assert payload["project"] == "housing"
    assert payload["objective"]["version"] == 0
    assert payload["modelling_decisions"]["version"] == 0
    assert payload["experiments_by_status"] == {}
    assert not (tmp_path / "reports").exists()


def test_journal_show_objective_context_and_conflicts(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    configure_local_project(tmp_path, name="housing")
    monkeypatch.chdir(tmp_path)
    runner = CliRunner()

    initial = runner.invoke(cli, ["journal", "show"])
    assert initial.exit_code == 0, initial.output
    data = json.loads(initial.output)
    assert data["project"] == "housing"
    assert data["objective"]["version"] == 0
    assert data["context"]["version"] == 0

    obj = runner.invoke(
        cli,
        ["journal", "objective", "--version", "0", "--text", "Minimize house MAE."],
    )
    assert obj.exit_code == 0, obj.output
    assert json.loads(obj.output)["record"]["version"] == 1

    # Stale version conflict on objective.
    stale_obj = runner.invoke(
        cli,
        ["journal", "objective", "--version", "0", "--text", "Other goal."],
    )
    assert stale_obj.exit_code == 1
    conflict = json.loads(stale_obj.output)
    assert conflict["action"] == "conflict"
    assert conflict["current"]["text"] == "Minimize house MAE."

    ctx_file = tmp_path / "ctx.md"
    ctx_file.write_text("Business constraint: coastal prices skew high.\n")
    ctx = runner.invoke(
        cli,
        ["journal", "context", "--version", "0", "--file", str(ctx_file)],
    )
    assert ctx.exit_code == 0, ctx.output
    assert json.loads(ctx.output)["record"]["version"] == 1

    stale_ctx = runner.invoke(
        cli,
        ["journal", "context", "--version", "0", "--text", "Overwrite"],
    )
    assert stale_ctx.exit_code == 1
    assert json.loads(stale_ctx.output)["action"] == "conflict"

    missing_body = runner.invoke(cli, ["journal", "objective", "--version", "1"])
    assert missing_body.exit_code == 2

    missing_ctx_body = runner.invoke(cli, ["journal", "context", "--version", "1"])
    assert missing_ctx_body.exit_code == 2

    empty_list = runner.invoke(cli, ["experiment", "list"])
    assert empty_list.exit_code == 0, empty_list.output
    assert json.loads(empty_list.output) == {"experiments": []}


def test_experiment_lifecycle_and_conflicts_via_cli(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    configure_local_project(tmp_path, name="housing")
    monkeypatch.chdir(tmp_path)
    runner = CliRunner()

    # Template rendering.
    tpl = runner.invoke(
        cli,
        [
            "experiment",
            "template",
            "--name",
            "target-encoding",
            "--question",
            "Does target encoding reduce MAE?",
        ],
    )
    assert tpl.exit_code == 0, tpl.output
    assert tpl.output.startswith("# target-encoding\n")
    assert "Does target encoding reduce MAE?" in tpl.output
    assert "**State:**" not in tpl.output
    assert "**Persisted report:**" not in tpl.output

    # Create idea in aside with template notes.
    created = runner.invoke(
        cli,
        [
            "experiment",
            "create",
            "--name",
            "target-encoding",
            "--question",
            "Does target encoding reduce MAE?",
            "--template",
        ],
    )
    assert created.exit_code == 0, created.output
    exp = json.loads(created.output)["experiment"]
    assert exp["status"] == "aside"
    assert exp["version"] == 1
    assert exp["source"] == "user"

    # Duplicate name returns conflict.
    dup = runner.invoke(
        cli,
        [
            "experiment",
            "create",
            "--name",
            "target-encoding",
            "--question",
            "Duplicate?",
        ],
    )
    assert dup.exit_code == 1
    dup_payload = json.loads(dup.output)
    assert dup_payload["action"] == "conflict"
    assert dup_payload["conflict"] == "name"

    # Decide aside <-> discarded.
    disc = runner.invoke(
        cli,
        [
            "experiment",
            "decide",
            "--name",
            "target-encoding",
            "--status",
            "discarded",
            "--version",
            "1",
        ],
    )
    assert disc.exit_code == 0, disc.output
    disc_ver = json.loads(disc.output)["experiment"]["version"]
    assert json.loads(disc.output)["experiment"]["status"] == "discarded"

    revive = runner.invoke(
        cli,
        [
            "experiment",
            "decide",
            "--name",
            "target-encoding",
            "--status",
            "aside",
            "--version",
            str(disc_ver),
        ],
    )
    assert revive.exit_code == 0, revive.output
    revive_ver = json.loads(revive.output)["experiment"]["version"]
    assert json.loads(revive.output)["experiment"]["status"] == "aside"

    # Promote aside -> backlog.
    prom = runner.invoke(
        cli,
        [
            "experiment",
            "promote",
            "--name",
            "target-encoding",
            "--version",
            str(revive_ver),
        ],
    )
    assert prom.exit_code == 0, prom.output
    ver = json.loads(prom.output)["experiment"]["version"]
    assert json.loads(prom.output)["experiment"]["status"] == "backlog"

    # Append notes with version check.
    appended = runner.invoke(
        cli,
        [
            "experiment",
            "notes",
            "--name",
            "target-encoding",
            "--append",
            "## Extra\n\nAppended line.",
            "--version",
            str(ver),
        ],
    )
    assert appended.exit_code == 0, appended.output
    ver2 = json.loads(appended.output)["experiment"]["version"]
    assert "Appended line." in json.loads(appended.output)["experiment"]["notes"]

    # Stale version on notes returns conflict.
    stale_notes = runner.invoke(
        cli,
        [
            "experiment",
            "notes",
            "--name",
            "target-encoding",
            "--text",
            "Stale",
            "--version",
            str(ver),
        ],
    )
    assert stale_notes.exit_code == 1
    assert json.loads(stale_notes.output)["action"] == "conflict"

    # Start -> conflict on second start -> release -> start -> abandon.
    started = runner.invoke(
        cli,
        ["experiment", "start", "--name", "target-encoding", "--version", str(ver2)],
    )
    assert started.exit_code == 0, started.output
    started_payload = json.loads(started.output)["experiment"]
    assert started_payload["status"] == "running"

    second_start = runner.invoke(
        cli,
        [
            "experiment",
            "start",
            "--name",
            "target-encoding",
            "--version",
            str(started_payload["version"]),
        ],
    )
    assert second_start.exit_code == 1
    assert json.loads(second_start.output)["reason"] == "already_running"
    running_ver = json.loads(second_start.output)["current"]["version"]

    released = runner.invoke(
        cli,
        [
            "experiment",
            "release",
            "--name",
            "target-encoding",
            "--version",
            str(running_ver),
        ],
    )
    assert released.exit_code == 0, released.output
    released_payload = json.loads(released.output)["experiment"]
    assert released_payload["status"] == "backlog"

    restarted = runner.invoke(
        cli,
        [
            "experiment",
            "start",
            "--name",
            "target-encoding",
            "--version",
            str(released_payload["version"]),
        ],
    )
    assert restarted.exit_code == 0, restarted.output
    restarted_ver = json.loads(restarted.output)["experiment"]["version"]

    abandoned = runner.invoke(
        cli,
        [
            "experiment",
            "abandon",
            "--name",
            "target-encoding",
            "--reason",
            "OOM on laptop",
            "--version",
            str(restarted_ver),
        ],
    )
    assert abandoned.exit_code == 0, abandoned.output
    abandoned_exp = json.loads(abandoned.output)["experiment"]
    assert abandoned_exp["status"] == "abandoned"
    assert abandoned_exp["abandon_reason"] == "OOM on laptop"

    # List & show.
    listed = runner.invoke(cli, ["experiment", "list", "--status", "abandoned"])
    assert listed.exit_code == 0, listed.output
    assert len(json.loads(listed.output)["experiments"]) == 1

    shown = runner.invoke(cli, ["experiment", "show", "--name", "target-encoding"])
    assert shown.exit_code == 0, shown.output
    assert json.loads(shown.output)["experiment"]["name"] == "target-encoding"

    missing = runner.invoke(cli, ["experiment", "show", "--name", "nope"])
    assert missing.exit_code == 1
    assert json.loads(missing.output)["reason"] == "missing_experiment"

    bad_notes = runner.invoke(
        cli, ["experiment", "notes", "--name", "target-encoding", "--version", "1"]
    )
    assert bad_notes.exit_code == 2

    for argv in (
        ["start"],
        ["decide", "--status", "aside"],
        ["promote"],
        ["notes", "--text", "x"],
        ["release"],
        ["abandon", "--reason", "x"],
    ):
        no_version = runner.invoke(
            cli, ["experiment", argv[0], "--name", "target-encoding", *argv[1:]]
        )
        assert no_version.exit_code == 2, argv
        assert "--version" in no_version.output


def test_experiment_check_source_and_duplicate_check_conflict(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    configure_local_project(tmp_path, name="housing")
    monkeypatch.chdir(tmp_path)
    runner = CliRunner()

    first = runner.invoke(
        cli,
        [
            "experiment",
            "create",
            "--name",
            "fix-skd002",
            "--question",
            "Address underfitting check SKD002",
            "--source-id",
            "01950000-0000-7000-8000-000000000001",
            "--check-code",
            "SKD002",
        ],
    )
    assert first.exit_code == 0, first.output
    assert "checks.SKD002" in json.loads(first.output)["experiment"]["source"]

    dup_check = runner.invoke(
        cli,
        [
            "experiment",
            "create",
            "--name",
            "fix-skd002-again",
            "--question",
            "Duplicate check idea",
            "--source-id",
            "01950000-0000-7000-8000-000000000001",
            "--check-code",
            "SKD002",
        ],
    )
    assert dup_check.exit_code == 1
    dup_check_payload = json.loads(dup_check.output)
    assert dup_check_payload["action"] == "conflict"
    assert dup_check_payload["conflict"] == "check"


def test_experiment_report_source_labels_and_version_mismatches(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import skore.agent
    from sklearn.datasets import make_regression
    from sklearn.dummy import DummyRegressor

    project = configure_local_project(tmp_path, name="housing")
    exp = skore.agent.create_experiment(
        project, "baseline", "Baseline score", status="backlog", notes="# baseline\n"
    )
    X, y = make_regression(n_samples=30, n_features=2, random_state=0)
    report = exp.run(DummyRegressor(), X, y, splitter=0.2)

    monkeypatch.chdir(tmp_path)
    runner = CliRunner()

    design_child = runner.invoke(
        cli,
        [
            "experiment",
            "create",
            "--name",
            "followup",
            "--question",
            "Follow up from baseline",
            "--source-id",
            report.id,
        ],
    )
    assert design_child.exit_code == 0, design_child.output
    assert json.loads(design_child.output)["experiment"]["source"] == "design:baseline"

    check_child = runner.invoke(
        cli,
        [
            "experiment",
            "create",
            "--name",
            "fix-skd001",
            "--question",
            "Fix check SKD001",
            "--source-id",
            report.id,
            "--check-code",
            "SKD001",
        ],
    )
    assert check_child.exit_code == 0, check_child.output
    assert (
        json.loads(check_child.output)["experiment"]["source"]
        == "audit:baseline:checks.SKD001"
    )

    # Journal show counts statuses.
    shown = runner.invoke(cli, ["journal", "show"])
    assert shown.exit_code == 0, shown.output
    counts = json.loads(shown.output)["experiments_by_status"]
    assert counts["history"] == 1
    assert counts["aside"] == 2

    # Version mismatches on decide / promote / start / release / abandon.
    for argv in [
        [
            "experiment",
            "decide",
            "--name",
            "followup",
            "--status",
            "discarded",
            "--version",
            "99",
        ],
        ["experiment", "promote", "--name", "followup", "--version", "99"],
        ["experiment", "start", "--name", "followup", "--version", "99"],
        ["experiment", "release", "--name", "followup", "--version", "99"],
        [
            "experiment",
            "abandon",
            "--name",
            "followup",
            "--reason",
            "nope",
            "--version",
            "99",
        ],
    ]:
        res = runner.invoke(cli, argv)
        assert res.exit_code == 1
        assert json.loads(res.output)["reason"] == "stale_version"

    # Same-target decide and promote are no-ops even with a stale version.
    same_decide = runner.invoke(
        cli,
        [
            "experiment",
            "decide",
            "--name",
            "followup",
            "--status",
            "aside",
            "--version",
            "99",
        ],
    )
    assert same_decide.exit_code == 0, same_decide.output
    assert json.loads(same_decide.output)["experiment"]["status"] == "aside"

    promoted = runner.invoke(
        cli,
        [
            "experiment",
            "promote",
            "--name",
            "followup",
            "--version",
            str(_current_version(runner, "followup")),
        ],
    )
    assert promoted.exit_code == 0, promoted.output
    same_promote = runner.invoke(
        cli,
        ["experiment", "promote", "--name", "followup", "--version", "1"],
    )
    assert same_promote.exit_code == 0, same_promote.output
    assert json.loads(same_promote.output)["experiment"]["status"] == "backlog"

    # Concurrent start with stale version reports already_running.
    started = runner.invoke(
        cli,
        [
            "experiment",
            "start",
            "--name",
            "followup",
            "--version",
            str(_current_version(runner, "followup")),
        ],
    )
    assert started.exit_code == 0, started.output
    stale_start = runner.invoke(
        cli,
        ["experiment", "start", "--name", "followup", "--version", "1"],
    )
    assert stale_start.exit_code == 1
    assert json.loads(stale_start.output)["reason"] == "already_running"

    # Release back to backlog so remaining assertions see non-running status.
    released = runner.invoke(
        cli,
        [
            "experiment",
            "release",
            "--name",
            "followup",
            "--version",
            str(_current_version(runner, "followup")),
        ],
    )
    assert released.exit_code == 0, released.output

    # Missing experiment on writes.
    missing = runner.invoke(
        cli, ["experiment", "start", "--name", "absent", "--version", "1"]
    )
    assert missing.exit_code == 1
    assert json.loads(missing.output)["reason"] == "missing_experiment"

    # Blank template name fails cleanly.
    blank_tpl = runner.invoke(cli, ["experiment", "template", "--name", "  "])
    assert blank_tpl.exit_code == 2

    # Invalid transitions raise usage/click error.
    bad_start = runner.invoke(
        cli, ["experiment", "start", "--name", "fix-skd001", "--version", "1"]
    )
    assert bad_start.exit_code != 0

    # Mutually exclusive text/file options fail cleanly.
    notes_file = tmp_path / "notes.md"
    notes_file.write_text("# followup\n\nReplaced via file.\n", encoding="utf-8")
    both = runner.invoke(
        cli,
        [
            "experiment",
            "notes",
            "--name",
            "followup",
            "--text",
            "hi",
            "--file",
            str(notes_file),
            "--version",
            "1",
        ],
    )
    assert both.exit_code == 2

    # Replace notes via --file.
    replaced = runner.invoke(
        cli,
        [
            "experiment",
            "notes",
            "--name",
            "followup",
            "--file",
            str(notes_file),
            "--version",
            str(_current_version(runner, "followup")),
        ],
    )
    assert replaced.exit_code == 0, replaced.output
    assert "Replaced via file." in json.loads(replaced.output)["experiment"]["notes"]


@pytest.mark.parametrize(
    "name", ["../evil", "a/b", "Has Space", "UPPER", "-lead", "dot.name", ""]
)
def test_experiment_create_rejects_unsafe_names(
    name: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    configure_local_project(tmp_path, name="housing")
    monkeypatch.chdir(tmp_path)

    result = CliRunner().invoke(
        cli, ["experiment", "create", "--name", name, "--question", "q"]
    )

    assert result.exit_code != 0
    assert "lowercase slug" in result.output
    listed = CliRunner().invoke(cli, ["experiment", "list"])
    assert json.loads(listed.output)["experiments"] == []


def test_experiment_create_accepts_readable_slugs(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    configure_local_project(tmp_path, name="housing")
    monkeypatch.chdir(tmp_path)

    for name in ("target-encoding", "baseline", "fix_skd002", "v2-trees"):
        result = CliRunner().invoke(
            cli, ["experiment", "create", "--name", name, "--question", "q"]
        )
        assert result.exit_code == 0, result.output
