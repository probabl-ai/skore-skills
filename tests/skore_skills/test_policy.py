"""Tests for ``.skore`` workspace-section policy helpers."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from click.testing import CliRunner

from skore_skills.cli import cli
from skore_skills.policy import (
    empty_policy,
    save_policy,
    set_policy_value,
)
from skore_skills.workspace import snapshot


def test_status_merges_policy_file(tmp_path: Path) -> None:
    """Saved policy appears under ``status`` and overrides inferred stage."""
    policy = empty_policy()
    policy["env_manager"] = "pixi"
    policy["loop"]["stage"] = "evaluate"
    save_policy(tmp_path, policy)
    payload = snapshot(tmp_path)
    assert payload["policy"]["env_manager"] == "pixi"
    assert payload["loop_stage"] == "evaluate"


def test_policy_set_cli(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """``policy set`` writes JSON the next ``status`` call can read."""
    monkeypatch.chdir(tmp_path)
    result = CliRunner().invoke(cli, ["policy", "set", "git.autocommit", "off"])
    assert result.exit_code == 0, result.output
    saved = json.loads((tmp_path / ".skore").read_text())
    assert saved["workspace"]["git"]["autocommit"] == "off"
    status = CliRunner().invoke(cli, ["status"])
    assert json.loads(status.output)["policy"]["git"]["autocommit"] == "off"


def test_policy_set_env_managed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """``env.managed`` accepts true/false aliases."""
    monkeypatch.chdir(tmp_path)
    result = CliRunner().invoke(cli, ["policy", "set", "env.managed", "false"])
    assert result.exit_code == 0, result.output
    saved = json.loads((tmp_path / ".skore").read_text())
    assert saved["workspace"]["env"]["managed"] is False
    status = json.loads(CliRunner().invoke(cli, ["status"]).output)
    assert status["policy"]["env"]["managed"] is False
    again = CliRunner().invoke(cli, ["policy", "set", "env.managed", "yes"])
    assert again.exit_code == 0, again.output
    assert json.loads(again.output)["env"]["managed"] is True


def test_policy_set_rejects_invalid_managed(tmp_path: Path) -> None:
    """Managed accepts only boolean aliases."""
    with pytest.raises(ValueError, match="true or false"):
        set_policy_value(tmp_path, "env.managed", "maybe")


def test_policy_set_notebooks_and_site(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """``notebooks`` and ``site`` persist as booleans."""
    monkeypatch.chdir(tmp_path)
    result = CliRunner().invoke(cli, ["policy", "set", "notebooks", "true"])
    assert result.exit_code == 0, result.output
    assert json.loads(result.output)["notebooks"] is True
    again = CliRunner().invoke(cli, ["policy", "set", "site", "off"])
    assert again.exit_code == 0, again.output
    assert json.loads(again.output)["site"] is False
    with pytest.raises(ValueError, match="true or false"):
        set_policy_value(tmp_path, "site", "maybe")


def test_policy_set_rejects_invalid_autocommit(tmp_path: Path) -> None:
    """Autocommit accepts only ``off`` or ``on``."""
    with pytest.raises(ValueError, match="off or on"):
        set_policy_value(tmp_path, "git.autocommit", "maybe")


def test_policy_set_snapshot_round_trip(tmp_path: Path) -> None:
    """``git.snapshot`` survives a later autocommit write and reloads."""
    from skore_skills.policy import load_policy

    policy = set_policy_value(tmp_path, "git.snapshot", "skipped")
    assert policy["git"]["snapshot"] == "skipped"
    assert policy["git"]["autocommit"] is None
    policy = set_policy_value(tmp_path, "git.autocommit", "on")
    assert policy["git"]["snapshot"] == "skipped"
    assert policy["git"]["autocommit"] == "on"
    assert load_policy(tmp_path)["git"]["snapshot"] == "skipped"
    with pytest.raises(ValueError, match="committed, declined, or skipped"):
        set_policy_value(tmp_path, "git.snapshot", "maybe")


def test_policy_set_setup_piece(tmp_path: Path) -> None:
    """Setup pieces persist ``done`` or ``declined``."""
    policy = set_policy_value(tmp_path, "setup.env", "done")
    assert policy["setup"]["env"] == "done"
    policy = set_policy_value(tmp_path, "setup.git", "declined")
    assert policy["setup"]["git"] == "declined"
    with pytest.raises(ValueError, match="done or declined"):
        set_policy_value(tmp_path, "setup.workspace", "maybe")


def test_policy_set_rejects_unknown_key(tmp_path: Path) -> None:
    """Unknown keys fail before writing."""
    with pytest.raises(ValueError, match="unknown policy key"):
        set_policy_value(tmp_path, "not-a-key", "x")


def test_save_policy_merges_existing_hub_keys(tmp_path: Path) -> None:
    """Unknown top-level keys survive a workspace write."""
    (tmp_path / ".skore").write_text(
        json.dumps({"api_key": "secret-token", "hub_uri": "https://hub.example"})
        + "\n",
        encoding="utf-8",
    )
    policy = empty_policy()
    policy["env_manager"] = "pixi"
    save_policy(tmp_path, policy)
    saved = json.loads((tmp_path / ".skore").read_text(encoding="utf-8"))
    assert saved["api_key"] == "secret-token"
    assert saved["hub_uri"] == "https://hub.example"
    assert saved["workspace"]["env_manager"] == "pixi"
    payload = snapshot(tmp_path)
    dumped = json.dumps(payload)
    assert "secret-token" not in dumped
    assert "api_key" not in dumped
    assert payload["policy"]["env_manager"] == "pixi"


def test_save_policy_rejects_skore_directory(tmp_path: Path) -> None:
    """A ``.skore`` directory is not a JSON file."""
    (tmp_path / ".skore").mkdir()
    with pytest.raises(ValueError, match="directory"):
        save_policy(tmp_path, empty_policy())


def test_infer_evaluate_until_audit_file(tmp_path: Path) -> None:
    """Smoke without an audit file is evaluate; audit file becomes backlog."""
    import skore.agent

    from tests.skore_skills.conftest import configure_local_project

    project = configure_local_project(tmp_path)
    (tmp_path / "data_analysis").mkdir()
    (tmp_path / "data_analysis" / "data_analysis.md").write_text(
        "# eda\n", encoding="utf-8"
    )
    exp = skore.agent.create_experiment(
        project, "baseline", "Does dummy work?", status="backlog"
    )
    exp.start()
    smoke = tmp_path / "tests" / "smoke"
    smoke.mkdir(parents=True)
    (smoke / "test_baseline.py").write_text("# smoke\n", encoding="utf-8")
    assert snapshot(tmp_path)["loop_stage"] == "evaluate"
    audit = tmp_path / "audit"
    audit.mkdir()
    (audit / "baseline.py").write_text("# audit\n", encoding="utf-8")
    assert snapshot(tmp_path)["loop_stage"] == "backlog"


def test_policy_set_rejects_audit_loop_stage(tmp_path: Path) -> None:
    """Audit is not a persistable loop stage."""
    with pytest.raises(ValueError, match="loop.stage must be one of"):
        set_policy_value(tmp_path, "loop.stage", "audit")


def test_policy_set_loop_keys(tmp_path: Path) -> None:
    """``loop.stage`` and ``loop.name`` persist on the nested mapping."""
    policy = set_policy_value(tmp_path, "loop.stage", "implement")
    assert policy["loop"]["stage"] == "implement"
    policy = set_policy_value(tmp_path, "loop.name", "baseline")
    assert policy["loop"]["name"] == "baseline"


def test_policy_set_project_and_mode_validation(tmp_path: Path) -> None:
    """Project locator keys and skore_mode validate cleanly."""
    policy = set_policy_value(tmp_path, "skore_mode", "hub")
    assert policy["skore_mode"] == "hub"
    policy = set_policy_value(tmp_path, "project.name", "demo")
    assert policy["project"]["name"] == "demo"
    policy = set_policy_value(tmp_path, "project.workspace", "acme")
    assert policy["project"]["workspace"] == "acme"
    policy = set_policy_value(tmp_path, "project.host", "https://skore.probabl.ai")
    assert policy["project"]["host"] == "https://skore.probabl.ai"
    with pytest.raises(ValueError, match="hub workspace must not contain '/'"):
        set_policy_value(tmp_path, "project.workspace", "acme/team")
    with pytest.raises(ValueError, match="skore_mode must be one of"):
        set_policy_value(tmp_path, "skore_mode", "s3")
    with pytest.raises(ValueError, match="data_analysis must be skipped"):
        set_policy_value(tmp_path, "data_analysis", "done")


def test_policy_set_cli_rejects_unknown_key(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Unknown keys fail at the CLI before a write."""
    monkeypatch.chdir(tmp_path)
    result = CliRunner().invoke(cli, ["policy", "set", "nope", "x"])
    assert result.exit_code != 0
    assert "unknown policy key" in result.output
    assert not (tmp_path / ".skore").exists()


def test_load_policy_managed_string_aliases(tmp_path: Path) -> None:
    """String managed aliases fold to booleans."""
    from skore_skills.policy import load_policy

    (tmp_path / ".skore").write_text(
        json.dumps({"workspace": {"env": {"managed": "YES"}}}) + "\n",
        encoding="utf-8",
    )
    assert load_policy(tmp_path)["env"]["managed"] is True
    (tmp_path / ".skore").write_text(
        json.dumps({"workspace": {"env": {"managed": "Off"}}}) + "\n",
        encoding="utf-8",
    )
    assert load_policy(tmp_path)["env"]["managed"] is False


def test_load_policy_ignores_non_object_and_flat_document(tmp_path: Path) -> None:
    """A JSON list and a flat ``.skore`` object are not a workspace policy."""
    from skore_skills.policy import load_policy

    (tmp_path / ".skore").write_text("[]\n", encoding="utf-8")
    assert load_policy(tmp_path) == empty_policy()
    (tmp_path / ".skore").write_text(
        json.dumps({"env_manager": "uv"}) + "\n", encoding="utf-8"
    )
    assert load_policy(tmp_path) == empty_policy()


def test_load_policy_rejects_skore_directory(tmp_path: Path) -> None:
    """``.skore`` as a directory is not a policy file."""
    from skore_skills.policy import load_policy

    (tmp_path / ".skore").mkdir()
    with pytest.raises(ValueError, match="directory"):
        load_policy(tmp_path)
