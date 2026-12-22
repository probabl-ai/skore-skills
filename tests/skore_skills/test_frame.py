"""Tests for ``skore-skills frame show``, ``frame set``, and ``frame clear``."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest
from click.testing import CliRunner

from skore_skills.cli import cli
from skore_skills.frame import frame_clear, frame_set, frame_show
from skore_skills.policy import set_policy_value
from skore_skills.workspace import snapshot
from tests.skore_skills.conftest import configure_local_project


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _seed(root: Path, **values: str | None) -> Any:
    project = configure_local_project(root)
    if values:
        version = int(project.journal()["modelling_decisions"]["version"])
        payload, code = frame_set(root, values, version=version)
        assert code == 0, payload
    return project


def _version(project: Any) -> int:
    return int(project.journal()["modelling_decisions"]["version"])


def _locked_iid(**overrides: str | None) -> dict[str, str | None]:
    rows: dict[str, str | None] = {
        "prediction_goal": "point_predictions",
        "deployment": "iid",
        "known_at_predict": "n/a",
        "metric_role": "point_error",
        "metric": "MAE",
        "baseline": "dummy",
        "baseline_note": "global mean",
        "folds": "5",
    }
    rows.update(overrides)
    return rows


def _question(payload: dict[str, Any], key: str) -> dict[str, Any]:
    questions = payload["questions"]
    assert isinstance(questions, list)
    return next(item for item in questions if item["key"] == key)


def _targets(*items: tuple[str, str]) -> str:
    return (
        json.dumps(
            {"targets": [{"column": column, "task": task} for column, task in items]}
        )
        + "\n"
    )


def test_missing_scaffold(tmp_path: Path) -> None:
    assert frame_show(tmp_path) == {"action": "stop", "reason": "missing_scaffold"}


def test_missing_project_locator_asks(tmp_path: Path) -> None:
    (tmp_path / "src").mkdir()
    assert frame_show(tmp_path) == {
        "action": "ask",
        "reason": "missing_project_locator",
    }


def test_frame_show_does_not_initialize_local_workspace(tmp_path: Path) -> None:
    (tmp_path / "src").mkdir()
    set_policy_value(tmp_path, "skore_mode", "local")
    set_policy_value(tmp_path, "project.name", "housing")

    payload = frame_show(tmp_path)

    assert payload["action"] == "ask"
    assert payload["reason"] == "missing_keys"
    assert payload["version"] == 0
    assert not (tmp_path / "reports").exists()


def test_blank_journal_asks_every_missing_decision(tmp_path: Path) -> None:
    _seed(tmp_path)
    _write(
        tmp_path / "scratch" / "data_analysis" / "extras.json",
        _targets(("label", "classification")),
    )

    payload = frame_show(tmp_path)

    assert payload["action"] == "ask"
    assert payload["reason"] == "missing_keys"
    assert payload["version"] == 0
    assert payload["missing"] == [
        "prediction_goal",
        "deployment",
        "known_at_predict",
        "metric_role",
        "metric",
        "baseline",
        "baseline_note",
        "folds",
    ]
    goal = _question(payload, "prediction_goal")
    assert goal["candidates"] == ["probabilities", "point_labels", "uncovered"]
    assert goal["reference"] == "references/prediction-goal.md"
    for key in ("horizon", "gap", "time_role", "generalize_to"):
        assert key not in payload["missing"]
    assert _question(payload, "baseline")["candidates"] == [
        "seasonal_naive",
        "group_mean",
        "logistic",
        "production",
        "dummy",
    ]


def test_time_deployment_sets_generalize_to_none_and_asks_remaining(
    tmp_path: Path,
) -> None:
    project = _seed(
        tmp_path,
        prediction_goal="point_predictions",
        deployment="time",
        generalize_to="store_id",
    )

    stored = project.journal()["modelling_decisions"]["values"]
    assert stored["generalize_to"] is None
    payload = frame_show(tmp_path)
    assert "generalize_to" not in payload["missing"]
    assert "horizon" in payload["missing"]
    assert "folds" in payload["missing"]
    horizon = _question(payload, "horizon")
    assert horizon["reference"] == "references/horizon-gap.md"
    assert "candidates" not in horizon
    assert _question(payload, "time_role")["reference"] == "references/time-role.md"


def test_iid_deployment_sets_inapplicable_fields_to_none_and_keeps_known_na(
    tmp_path: Path,
) -> None:
    project = _seed(tmp_path, **_locked_iid(time_role="covariate"))

    stored = project.journal()["modelling_decisions"]["values"]
    assert stored["horizon"] is None
    assert stored["gap"] is None
    assert stored["time_role"] is None
    assert stored["generalize_to"] is None
    assert stored["known_at_predict"] == "n/a"

    payload = frame_show(tmp_path)
    assert payload["action"] == "proceed"
    assert payload["reason"] == "locked"
    assert payload["version"] == 1
    assert payload["translation"] == {
        "splitter": "KFold",
        "pattern": "A",
        "scheme": None,
        "n_splits": 5,
        "horizons": None,
        "horizon_unit": None,
        "gap": None,
        "gap_unit": None,
        "groups": None,
        "report": None,
        "metric": "MAE",
        "task": "",
        "targets": [],
    }


def test_stale_inapplicable_string_is_surfaced_by_frame_show(tmp_path: Path) -> None:
    """Direct project writes that leave inapplicable keys non-null do not proceed."""
    project = configure_local_project(tmp_path)
    project.set_modelling_decisions(
        {
            "prediction_goal": "point_predictions",
            "deployment": "iid",
            "horizon": "7 day",
            "gap": None,
            "generalize_to": None,
            "known_at_predict": "n/a",
            "time_role": None,
            "metric_role": "point_error",
            "metric": "MAE",
            "baseline": "dummy",
            "baseline_note": "global mean",
            "folds": "5",
        },
        0,
    )
    payload = frame_show(tmp_path)
    assert payload["action"] == "ask"
    assert payload["reason"] == "stale_inapplicable"
    assert payload["missing"] == ["horizon"]
    assert snapshot(tmp_path)["modeling_decisions"] == "draft"


def test_locked_time_translates_to_a_date_splitter(tmp_path: Path) -> None:
    _seed(
        tmp_path,
        **_locked_iid(
            deployment="time",
            horizon="7 day",
            gap="7 day",
            time_role="sort_key",
            baseline="seasonal_naive",
            baseline_note="last observed week",
            folds="4",
        ),
    )

    payload = frame_show(tmp_path)

    assert payload["action"] == "proceed"
    assert payload["translation"]["splitter"] is None
    assert payload["translation"]["pattern"] == "B"
    assert payload["translation"]["scheme"] == "date_time"
    assert payload["translation"]["groups"] is None
    assert payload["translation"]["n_splits"] == 4
    assert payload["translation"]["horizons"] == [7]
    assert payload["translation"]["horizon_unit"] == "day"
    assert payload["translation"]["gap"] == 7
    assert payload["translation"]["gap_unit"] == "day"


def test_locked_groups_translate_to_group_kfold(tmp_path: Path) -> None:
    project = _seed(
        tmp_path,
        **_locked_iid(
            deployment="groups",
            generalize_to="store_id",
            known_at_predict="region",
            baseline="group_mean",
            baseline_note="region",
        ),
    )

    stored = project.journal()["modelling_decisions"]["values"]
    assert stored["horizon"] is None
    assert stored["gap"] is None
    assert stored["time_role"] is None
    payload = frame_show(tmp_path)
    assert payload["translation"]["splitter"] == "GroupKFold"
    assert payload["translation"]["pattern"] == "B"
    assert payload["translation"]["groups"] == "store_id"
    assert payload["translation"]["n_splits"] == 5


def test_one_fold_translates_to_estimator_report(tmp_path: Path) -> None:
    _seed(tmp_path, **_locked_iid(folds="1"))

    payload = frame_show(tmp_path)

    assert payload["translation"]["splitter"] is None
    assert payload["translation"]["report"] == "EstimatorReport"
    assert payload["translation"]["n_splits"] is None


def test_predefined_folds_translate_to_prefit(tmp_path: Path) -> None:
    _seed(tmp_path, **_locked_iid(folds="predefined"))

    payload = frame_show(tmp_path)

    assert payload["action"] == "proceed"
    translation = payload["translation"]
    assert translation["splitter"] == "prefit"
    assert translation["report"] == "EstimatorReport"
    assert translation["n_splits"] is None
    assert translation["pattern"] is None
    assert translation["scheme"] is None


def test_predefined_time_does_not_become_a_date_splitter(tmp_path: Path) -> None:
    _seed(
        tmp_path,
        **_locked_iid(
            deployment="time",
            horizon="7 day",
            gap="7 day",
            time_role="sort_key",
            baseline="seasonal_naive",
            baseline_note="last observed week",
            folds="predefined",
        ),
    )

    payload = frame_show(tmp_path)

    assert payload["translation"]["splitter"] == "prefit"
    assert payload["translation"]["scheme"] is None
    assert payload["translation"]["pattern"] is None
    assert payload["translation"]["report"] == "EstimatorReport"


def test_prefit_is_not_a_folds_cell(tmp_path: Path) -> None:
    _seed(tmp_path, **_locked_iid(folds="prefit"))

    payload = frame_show(tmp_path)

    assert payload["reason"] == "missing_keys"
    assert "folds" in payload["missing"]


def test_horizon_list_locks_with_one_baseline(tmp_path: Path) -> None:
    _seed(
        tmp_path,
        **_locked_iid(
            deployment="time",
            horizon="1 hour, 24 hour",
            gap="0 hour",
            time_role="sort_key",
            baseline="seasonal_naive",
            baseline_note="last week",
        ),
    )

    payload = frame_show(tmp_path)

    assert payload["action"] == "proceed"
    assert payload["translation"]["horizons"] == [1, 24]
    assert payload["translation"]["horizon_unit"] == "hour"
    assert payload["translation"]["gap"] == 0
    assert payload["decisions"]["baseline"] == "seasonal_naive"


def test_several_baselines_stay_open(tmp_path: Path) -> None:
    """The baseline cell and its note are one token and one phrase."""
    _seed(
        tmp_path,
        **_locked_iid(
            baseline="dummy, logistic",
            baseline_note="majority class; logistic probabilities",
        ),
    )

    payload = frame_show(tmp_path)

    assert "baseline" in payload["missing"]
    assert "baseline_note" in payload["missing"]


def test_zero_gap_with_a_longer_horizon_proceeds(tmp_path: Path) -> None:
    _seed(
        tmp_path,
        **_locked_iid(
            deployment="time",
            horizon="7 day",
            gap="0 day",
            time_role="sort_key",
            baseline="seasonal_naive",
            baseline_note="last observed week",
        ),
    )

    payload = frame_show(tmp_path)

    assert payload["action"] == "proceed"
    assert payload["translation"]["gap"] == 0
    assert payload["translation"]["horizons"] == [7]


def test_mismatched_gap_units_ask_instead_of_converting(tmp_path: Path) -> None:
    _seed(
        tmp_path,
        **_locked_iid(
            deployment="time",
            horizon="7 day",
            gap="24 hour",
            time_role="sort_key",
            baseline="seasonal_naive",
            baseline_note="last observed week",
        ),
    )

    assert frame_show(tmp_path)["reason"] == "gap_unit_mismatch"


def test_group_mean_on_the_generalize_to_column_does_not_lock(tmp_path: Path) -> None:
    _seed(
        tmp_path,
        **_locked_iid(
            deployment="groups",
            generalize_to="store_id",
            known_at_predict="store_id",
            baseline="group_mean",
            baseline_note="store_id",
        ),
    )

    payload = frame_show(tmp_path)

    assert payload["action"] == "ask"
    assert payload["reason"] == "group_mean_on_generalize_to"
    assert "seasonal_naive" not in payload["candidates"]
    assert "group_mean" in payload["candidates"]


def test_iid_rejects_a_seasonal_baseline(tmp_path: Path) -> None:
    """A time-only baseline is asked again once deployment is iid."""
    _seed(tmp_path, **_locked_iid(baseline="seasonal_naive"))

    payload = frame_show(tmp_path)

    assert payload["missing"] == ["baseline"]
    assert payload["candidates"] == ["production", "dummy"]


def test_iid_baseline_omits_seasonal_naive(tmp_path: Path) -> None:
    _seed(tmp_path, **_locked_iid(baseline="", baseline_note=""))

    payload = frame_show(tmp_path)

    assert "baseline" in payload["missing"]
    assert _question(payload, "baseline")["candidates"] == ["production", "dummy"]
    assert _question(payload, "baseline")["reference"] == "references/baseline.md"


def test_revise_asks_on_complete_block(tmp_path: Path) -> None:
    _seed(tmp_path, **_locked_iid())

    revise = frame_show(tmp_path, revise=True)

    assert revise["action"] == "ask"
    assert revise["reason"] == "revise"
    assert revise["choices"] == ["modify", "keep", "stop"]
    assert frame_show(tmp_path)["action"] == "proceed"


def test_status_reads_the_block(tmp_path: Path) -> None:
    assert snapshot(tmp_path)["modeling_decisions"] == "missing"
    _seed(tmp_path, prediction_goal="point_predictions")
    assert snapshot(tmp_path)["modeling_decisions"] == "draft"
    _seed(tmp_path, **_locked_iid())
    assert snapshot(tmp_path)["modeling_decisions"] == "locked"


def test_unsupported_task_uses_the_fallback(tmp_path: Path) -> None:
    _seed(tmp_path)
    _write(
        tmp_path / "scratch" / "data_analysis" / "extras.json",
        _targets(("segment", "clustering")),
    )

    payload = frame_show(tmp_path)

    assert payload["action"] == "ask"
    assert payload["reason"] == "uncovered"
    assert payload["reference"] == "references/fallback.md"
    assert payload["context"] == {"task": "clustering", "targets": ["segment"]}
    assert "candidates" not in payload


def test_uncovered_prose_sets_inapplicable_none_and_locks_without_translation(
    tmp_path: Path,
) -> None:
    project = _seed(
        tmp_path,
        prediction_goal="uncovered",
        metric="a clustering that matches the known segments",
        baseline_note="one cluster per site",
    )
    stored = project.journal()["modelling_decisions"]["values"]
    assert stored["deployment"] is None
    assert stored["folds"] is None

    locked = frame_show(tmp_path)
    assert locked["action"] == "proceed"
    assert locked["translation"] is None


def test_partial_uncovered_block_uses_the_fallback(tmp_path: Path) -> None:
    _seed(tmp_path, prediction_goal="uncovered")
    payload = frame_show(tmp_path)
    assert payload["missing"] == ["metric", "baseline_note"]
    assert _question(payload, "metric")["reference"] == "references/fallback.md"


def test_corrupt_task_file_and_unusable_targets_leave_full_menu(tmp_path: Path) -> None:
    _seed(tmp_path)
    extras = tmp_path / "scratch" / "data_analysis" / "extras.json"
    full_menu = [
        "probabilities",
        "point_labels",
        "intervals",
        "point_predictions",
        "uncovered",
    ]
    for text in [
        "{",
        "[]",
        json.dumps({"targets": {"column": "label", "task": "classification"}}),
        json.dumps({"targets": []}),
        json.dumps(
            {
                "targets": [
                    "label",
                    {"column": 1, "task": "regression"},
                    {"column": "amount", "task": None},
                    {"column": " ", "task": "classification"},
                    {"column": "label", "task": " "},
                ]
            }
        ),
    ]:
        _write(extras, text)
        payload = frame_show(tmp_path)
        assert _question(payload, "prediction_goal")["candidates"] == full_menu


def test_regression_and_multioutput_target_menus(tmp_path: Path) -> None:
    _seed(tmp_path)
    extras = tmp_path / "scratch" / "data_analysis" / "extras.json"
    _write(extras, _targets(("amount", "regression")))
    assert _question(frame_show(tmp_path), "prediction_goal")["candidates"] == [
        "intervals",
        "point_predictions",
        "uncovered",
    ]

    _write(extras, _targets(("load", "regression"), ("temp", "regression")))
    assert _question(frame_show(tmp_path), "prediction_goal")["candidates"] == [
        "intervals",
        "point_predictions",
        "uncovered",
    ]

    _seed(tmp_path, **_locked_iid())
    payload = frame_show(tmp_path)
    assert payload["translation"]["task"] == "multioutput-regression"
    assert payload["translation"]["targets"] == ["load", "temp"]


def test_multioutput_classification_and_mixed_are_uncovered(tmp_path: Path) -> None:
    _seed(tmp_path)
    extras = tmp_path / "scratch" / "data_analysis" / "extras.json"
    _write(
        extras, _targets(("label_a", "classification"), ("label_b", "classification"))
    )
    payload = frame_show(tmp_path)
    assert payload["reason"] == "uncovered"
    assert payload["context"] == {
        "task": "multioutput-classification",
        "targets": ["label_a", "label_b"],
    }

    _write(extras, _targets(("amount", "regression"), ("label", "classification")))
    payload = frame_show(tmp_path)
    assert payload["reason"] == "uncovered"
    assert payload["context"] == {
        "task": "mixed",
        "targets": ["amount", "label"],
    }


@pytest.mark.parametrize(
    ("goal", "expected"),
    [
        ("probabilities", ["proper_score", "ranking", "imposed"]),
        ("point_labels", ["thresholded", "ranking", "imposed"]),
        ("intervals", ["proper_score", "imposed"]),
    ],
)
def test_metric_role_candidates_follow_the_goal(
    tmp_path: Path, goal: str, expected: list[str]
) -> None:
    _seed(
        tmp_path,
        prediction_goal=goal,
        deployment="iid",
        known_at_predict="n/a",
    )
    payload = frame_show(tmp_path)
    assert "metric_role" in payload["missing"]
    assert _question(payload, "metric_role")["candidates"] == expected


def test_uncovered_goal_metric_menu_is_the_full_list() -> None:
    from skore_skills.frame import _metric_candidates

    assert _metric_candidates("uncovered") == [
        "imposed",
        "proper_score",
        "ranking",
        "thresholded",
        "point_error",
    ]


def test_probability_baseline_includes_logistic(tmp_path: Path) -> None:
    _seed(
        tmp_path,
        prediction_goal="probabilities",
        deployment="iid",
        known_at_predict="n/a",
        metric_role="proper_score",
        metric="log loss",
    )
    payload = frame_show(tmp_path)
    assert "baseline" in payload["missing"]
    assert _question(payload, "baseline")["candidates"] == [
        "logistic",
        "production",
        "dummy",
    ]


def test_blank_or_unparsable_horizon_stays_missing(tmp_path: Path) -> None:
    _seed(
        tmp_path,
        prediction_goal="point_predictions",
        deployment="time",
        horizon="1 hour,",
    )
    assert "horizon" in frame_show(tmp_path)["missing"]

    _seed(tmp_path, horizon="soon")
    payload = frame_show(tmp_path)
    assert "horizon" in payload["missing"]
    assert "candidates" not in _question(payload, "horizon")


def test_frame_clear_dependents_and_conflict(tmp_path: Path) -> None:
    _seed(tmp_path, **_locked_iid())
    payload, code = frame_clear(tmp_path, "metric", version=1)
    assert code == 0
    assert payload["blanked"] == ["metric"]
    assert payload["version"] == 2
    assert payload["gate"]["missing"] == ["metric"]

    # Stale version returns conflict and re-shows the gate, even if the cell
    # was concurrently cleared.
    conflict, code = frame_clear(tmp_path, "folds", version=1)
    assert code == 1
    assert conflict["action"] == "conflict"
    assert conflict["reason"] == "stale_version"
    assert conflict["gate"]["version"] == 2

    same_cell_conflict, code = frame_clear(tmp_path, "metric", version=1)
    assert code == 1
    assert same_cell_conflict["action"] == "conflict"
    assert same_cell_conflict["reason"] == "stale_version"
    assert same_cell_conflict["gate"]["version"] == 2


def test_frame_clear_from_uncovered_resets_none_fields_to_empty(tmp_path: Path) -> None:
    project = configure_local_project(tmp_path)
    _, code = frame_set(
        tmp_path,
        {
            "prediction_goal": "uncovered",
            "metric": "hit@10",
            "baseline_note": "most popular item",
        },
        version=0,
    )
    assert code == 0

    payload, code = frame_clear(tmp_path, "prediction_goal", version=_version(project))
    assert code == 0
    assert payload["blanked"] == [
        "prediction_goal",
        "metric_role",
        "metric",
        "baseline_note",
    ]
    stored = project.journal()["modelling_decisions"]["values"]
    assert all(value == "" for value in stored.values())


def test_frame_clear_cascades(tmp_path: Path) -> None:
    project = _seed(tmp_path, **_locked_iid())
    p, _ = frame_clear(tmp_path, "prediction_goal", version=_version(project))
    assert p["blanked"] == ["prediction_goal", "metric_role", "metric"]

    project = _seed(
        tmp_path,
        **_locked_iid(
            known_at_predict="store_id",
            baseline="group_mean",
            baseline_note="store_id",
        ),
    )
    p, _ = frame_clear(tmp_path, "known_at_predict", version=_version(project))
    assert p["blanked"] == ["known_at_predict", "baseline", "baseline_note"]

    project = _seed(tmp_path, **_locked_iid(known_at_predict="none"))
    p, _ = frame_clear(tmp_path, "known_at_predict", version=_version(project))
    assert p["blanked"] == ["known_at_predict"]

    project = _seed(tmp_path, **_locked_iid())
    p, _ = frame_clear(tmp_path, "deployment", version=_version(project))
    assert p["blanked"] == [
        "deployment",
        "horizon",
        "gap",
        "time_role",
        "generalize_to",
    ]

    project = _seed(tmp_path, **_locked_iid())
    p, _ = frame_clear(tmp_path, "metric_role", version=_version(project))
    assert p["blanked"] == ["metric_role", "metric"]

    project = _seed(tmp_path, **_locked_iid())
    p, _ = frame_clear(tmp_path, "baseline", version=_version(project))
    assert p["blanked"] == ["baseline", "baseline_note"]


def test_frame_set_conflict_and_cli(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)
    missing = CliRunner().invoke(cli, ["frame", "show"])
    assert missing.exit_code == 0, missing.output
    assert json.loads(missing.output)["reason"] == "missing_scaffold"

    configure_local_project(tmp_path)
    res = CliRunner().invoke(
        cli,
        [
            "frame",
            "set",
            "--version",
            "0",
            "prediction_goal=point_predictions",
            "deployment=iid",
            "known_at_predict=n/a",
            "metric_role=point_error",
            "metric=MAE",
            "baseline=dummy",
            "baseline_note=global mean",
            "folds=5",
        ],
    )
    assert res.exit_code == 0, res.output
    data = json.loads(res.output)
    assert data["action"] == "updated"
    assert data["version"] == 1
    assert data["values"]["horizon"] is None
    assert data["gate"]["action"] == "proceed"

    stale = CliRunner().invoke(cli, ["frame", "set", "--version", "0", "metric=RMSE"])
    assert stale.exit_code == 1
    assert json.loads(stale.output)["action"] == "conflict"

    bad_pair = CliRunner().invoke(cli, ["frame", "set", "--version", "1", "metric"])
    assert bad_pair.exit_code == 2

    bad_key = CliRunner().invoke(
        cli, ["frame", "set", "--version", "1", "unknown_cell=x"]
    )
    assert bad_key.exit_code == 2

    clear_unknown = CliRunner().invoke(
        cli, ["frame", "clear", "--cell", "splitter", "--version", "1"]
    )
    assert clear_unknown.exit_code == 2

    clear_empty = CliRunner().invoke(
        cli, ["frame", "clear", "--cell", "horizon", "--version", "1"]
    )
    assert clear_empty.exit_code == 2
    assert "horizon is empty" in clear_empty.output

    clear_ok = CliRunner().invoke(
        cli, ["frame", "clear", "--cell", "metric", "--version", "1"]
    )
    assert clear_ok.exit_code == 0, clear_ok.output
    assert json.loads(clear_ok.output)["blanked"] == ["metric"]


def test_frame_clear_cli_requires_version() -> None:
    result = CliRunner().invoke(cli, ["frame", "clear", "--cell", "metric"])

    assert result.exit_code == 2
    assert "--version" in result.output
