"""Read and update the project's modelling decisions and framing gate."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from skore_skills.project import (
    is_conflict_error,
    local_workspace_uninitialized,
    project_locator,
    require_project,
    try_open_project,
)

_QUANTITY = re.compile(r"^(?P<value>\d+(?:\.\d+)?)\s+(?P<unit>[A-Za-z]+)$")
_FOLDS = re.compile(r"^[1-9]\d*$")
_PREDEFINED = "predefined"

_LABELS = (
    ("Prediction goal", "prediction_goal"),
    ("Deployment", "deployment"),
    ("Horizon", "horizon"),
    ("Gap", "gap"),
    ("Generalize to", "generalize_to"),
    ("Known at predict", "known_at_predict"),
    ("Time role", "time_role"),
    ("Metric role", "metric_role"),
    ("Metric", "metric"),
    ("Baseline", "baseline"),
    ("Baseline note", "baseline_note"),
    ("Folds", "folds"),
)
_DECISION_KEYS = tuple(key for _, key in _LABELS)
_DECISION_KEY_SET = frozenset(_DECISION_KEYS)

_REFERENCES = {
    "prediction_goal": "references/prediction-goal.md",
    "deployment": "references/deployment.md",
    "horizon": "references/horizon-gap.md",
    "gap": "references/horizon-gap.md",
    "time_role": "references/time-role.md",
    "generalize_to": "references/generalize-to.md",
    "known_at_predict": "references/generalize-to.md",
    "metric_role": "references/metric-role.md",
    "metric": "references/metric-role.md",
    "baseline": "references/baseline.md",
    "baseline_note": "references/baseline.md",
    "folds": "references/validation.md",
}
_BASELINES = (
    "seasonal_naive",
    "group_mean",
    "logistic",
    "production",
    "dummy",
)

_GOALS = (
    "probabilities",
    "point_labels",
    "intervals",
    "point_predictions",
)
_FALLBACK = "references/fallback.md"
_SUPPORTED_TASKS = frozenset(
    {"", "classification", "regression", "multioutput-regression"}
)
_REVISE = ["modify", "keep", "stop"]
_TIME_KEYS = ("horizon", "gap", "time_role")
_GROUP_KEYS = ("generalize_to",)


def _empty(value: str | None) -> bool:
    if value is None:
        return True
    text = value.strip()
    if not text:
        return True
    return text.startswith("<") and text.endswith(">")


def _str(value: str | None) -> str:
    return "" if value is None else value.strip()


def _normalize_values(raw: dict[str, str | None]) -> dict[str, str | None]:
    """Return a 12-key map keeping explicit ``None`` and stripping strings."""
    rows: dict[str, str | None] = {}
    for key in _DECISION_KEYS:
        if key not in raw:
            rows[key] = ""
            continue
        val = raw[key]
        if val is None:
            rows[key] = None
        else:
            cleaned = val.strip()
            rows[key] = "" if _empty(cleaned) else cleaned
    return rows


def _read_decisions(root: Path) -> tuple[dict[str, str | None], int]:
    """Read modelling decisions and version from the configured project."""
    project = require_project(root)
    record = project.journal()["modelling_decisions"]
    return _normalize_values(record["values"]), int(record["version"])


def _raw_rows(root: Path, *, project: Any | None = None) -> dict[str, str | None]:
    """Read modelling decisions as a normalized 12-key map."""
    if project is None:
        project = try_open_project(root)
    if project is None:
        return dict.fromkeys(_DECISION_KEYS, "")
    record = project.journal()["modelling_decisions"]
    return _normalize_values(record["values"])


def _recorded_targets(root: Path) -> tuple[str, list[str]]:
    """Return the joint task and the confirmed target columns.

    ``extras.json`` stores ``targets``, a list of ``{column, task}``.
    One entry keeps that entry's task. Several regression entries are
    ``multioutput-regression``. Any other combination is returned as
    its own task name so framing can refuse it.
    """
    path = root / "scratch" / "data_analysis" / "extras.json"
    if not path.is_file():
        return "", []
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return "", []
    entries = payload.get("targets") if isinstance(payload, dict) else None
    if not isinstance(entries, list):
        return "", []
    columns: list[str] = []
    tasks: list[str] = []
    for entry in entries:
        if not isinstance(entry, dict):
            continue
        column = entry.get("column")
        task = entry.get("task")
        if not isinstance(column, str) or not isinstance(task, str):
            continue
        column = column.strip()
        task = task.strip()
        if column and task:
            columns.append(column)
            tasks.append(task)
    if not columns:
        return "", []
    if len(columns) == 1:
        return tasks[0], columns
    if all(task == "regression" for task in tasks):
        return "multioutput-regression", columns
    if all(task == "classification" for task in tasks):
        return "multioutput-classification", columns
    return "mixed", columns


def _goal_candidates(root: Path) -> list[str]:
    task, _targets = _recorded_targets(root)
    if task == "classification":
        goals = ["probabilities", "point_labels"]
    elif task in {"regression", "multioutput-regression"}:
        goals = ["intervals", "point_predictions"]
    else:
        goals = list(_GOALS)
    goals.append("uncovered")
    return goals


def _metric_candidates(goal: str) -> list[str]:
    if goal == "probabilities":
        return ["proper_score", "ranking", "imposed"]
    if goal == "point_labels":
        return ["thresholded", "ranking", "imposed"]
    if goal == "intervals":
        return ["proper_score", "imposed"]
    if goal == "point_predictions":
        return ["point_error", "imposed"]
    return ["imposed", "proper_score", "ranking", "thresholded", "point_error"]


def _baseline_tokens(value: str | None) -> list[str]:
    return [part.strip() for part in _str(value).split(",") if part.strip()]


def _note_parts(value: str | None) -> list[str]:
    return [part.strip() for part in _str(value).split(";") if part.strip()]


def _baseline_candidates(rows: dict[str, str | None]) -> list[str]:
    deployment = _str(rows["deployment"])
    if not deployment:
        return list(_BASELINES)
    candidates: list[str] = []
    if deployment == "time":
        candidates.append("seasonal_naive")
    known = _str(rows["known_at_predict"])
    if known and known != "n/a":
        candidates.append("group_mean")
    if _str(rows["prediction_goal"]) == "probabilities":
        candidates.append("logistic")
    candidates.extend(["production", "dummy"])
    return candidates


def _candidates(root: Path, key: str, rows: dict[str, str | None]) -> list[str] | None:
    if key == "prediction_goal":
        return _goal_candidates(root)
    if key == "deployment":
        return ["iid", "time", "groups"]
    if key == "time_role":
        return ["sort_key", "covariate"]
    if key == "metric_role":
        return _metric_candidates(_str(rows["prediction_goal"]))
    if key == "baseline":
        return _baseline_candidates(rows)
    return None


def _quantity(value: str) -> tuple[float, str] | None:
    match = _QUANTITY.fullmatch(value.strip())
    if match is None:
        return None
    return float(match.group("value")), match.group("unit").lower()


def _quantities(value: str) -> list[tuple[float, str]] | None:
    parts = [part.strip() for part in value.split(",")]
    if any(not part for part in parts):
        return None
    parsed: list[tuple[float, str]] = []
    for part in parts:
        item = _quantity(part)
        if item is None:
            return None
        parsed.append(item)
    if len({unit for _, unit in parsed}) != 1:
        return None
    return parsed


def _number(value: float) -> int | float:
    return int(value) if value.is_integer() else value


def _inapplicable(rows: dict[str, str | None], key: str) -> bool:
    if _str(rows["prediction_goal"]) == "uncovered":
        return key not in {"prediction_goal", "metric", "baseline_note"}
    deployment = _str(rows["deployment"])
    if key in _TIME_KEYS:
        return deployment in {"iid", "groups"}
    if key in _GROUP_KEYS:
        return deployment in {"iid", "time"}
    return False


def _valid(root: Path, key: str, rows: dict[str, str | None]) -> bool:
    raw = rows[key]
    if _inapplicable(rows, key):
        return raw is None
    if raw is None or not raw.strip():
        return False
    value = raw.strip()
    if key == "horizon":
        return _quantities(value) is not None
    if key == "gap":
        return _quantity(value) is not None
    if key == "folds":
        return value == _PREDEFINED or _FOLDS.fullmatch(value) is not None
    if key == "generalize_to":
        return value != "n/a"
    if key == "baseline":
        tokens = _baseline_tokens(value)
        menu = _baseline_candidates(rows)
        return len(tokens) == 1 and tokens[0] in menu
    if key == "baseline_note":
        tokens = _baseline_tokens(rows["baseline"])
        notes = _note_parts(value)
        if tokens:
            return len(tokens) == 1 and len(notes) == 1
        return len(notes) == 1
    allowed = _candidates(root, key, rows)
    if allowed is None:
        return True
    return value in allowed


def _required(rows: dict[str, str | None]) -> list[str]:
    if _str(rows["prediction_goal"]) == "uncovered":
        return ["prediction_goal", "metric", "baseline_note"]
    keys = ["prediction_goal", "deployment"]
    deployment = _str(rows["deployment"])
    if deployment == "time":
        keys.extend(["horizon", "gap", "time_role"])
    elif deployment == "groups":
        keys.append("generalize_to")
    keys.extend(
        [
            "known_at_predict",
            "metric_role",
            "metric",
            "baseline",
            "baseline_note",
            "folds",
        ]
    )
    return keys


def _effective(rows: dict[str, str | None]) -> dict[str, str | None]:
    values: dict[str, str | None] = {}
    for key in _DECISION_KEYS:
        if _inapplicable(rows, key):
            values[key] = None
        else:
            values[key] = rows[key]
    return values


def _note_names(note: str) -> set[str]:
    return {part for part in re.split(r"[\s,]+", note.strip()) if part}


def _conflict(rows: dict[str, str | None]) -> str:
    if _str(rows["prediction_goal"]) == "uncovered":
        return ""
    if _str(rows["deployment"]) == "time":
        horizons = _quantities(_str(rows["horizon"]))
        gap = _quantity(_str(rows["gap"]))
        if horizons and gap and horizons[0][1] != gap[1]:
            return "gap_unit_mismatch"
    generalize = _str(rows["generalize_to"])
    tokens = _baseline_tokens(rows["baseline"])
    notes = _note_parts(rows["baseline_note"])
    if len(tokens) == len(notes) and generalize not in {"", "n/a"}:
        for token, note in zip(tokens, notes, strict=True):
            if token == "group_mean" and (
                note == generalize or generalize in _note_names(note)
            ):
                return "group_mean_on_generalize_to"
    return ""


def _is_complete(root: Path, rows: dict[str, str | None]) -> bool:
    if not _str(rows["prediction_goal"]):
        return False
    if any(not _valid(root, key, rows) for key in _required(rows)):
        return False
    if any(
        _inapplicable(rows, key) and rows[key] is not None for key in _DECISION_KEYS
    ):
        return False
    return not _conflict(rows)


def modeling_decisions_state(root: Path, *, project: Any | None = None) -> str:
    """Return ``missing``, ``draft``, or ``locked`` derived from stored values."""
    if project is None:
        project = try_open_project(root)
    if project is None:
        return "missing"
    record = project.journal()["modelling_decisions"]
    rows = _normalize_values(record["values"])
    if not any(_str(value) for value in rows.values()):
        return "missing"
    if _is_complete(root, rows):
        return "locked"
    return "draft"


def _translation(root: Path, rows: dict[str, str | None]) -> dict[str, Any] | None:
    if _str(rows["prediction_goal"]) == "uncovered":
        return None
    effective = _effective(rows)
    deployment = _str(effective["deployment"])
    time = deployment == "time"
    horizons = _quantities(_str(effective["horizon"])) if time else None
    gap = _quantity(_str(effective["gap"])) if time else None
    folds = _str(effective["folds"])
    predefined = folds == _PREDEFINED
    holdout = folds == "1"
    splitter = "prefit" if predefined else None
    pattern = None
    scheme = None
    groups = None
    if not predefined and not holdout and time:
        pattern, scheme = "B", "date_time"
    elif not predefined and not holdout and deployment == "groups":
        splitter, pattern = "GroupKFold", "B"
        groups = _str(effective["generalize_to"])
    elif not predefined and not holdout:
        splitter, pattern = "KFold", "A"
    scored_once = holdout or predefined
    task, targets = _recorded_targets(root)
    return {
        "splitter": splitter,
        "pattern": pattern,
        "scheme": scheme,
        "n_splits": None if scored_once or not folds.isdigit() else int(folds),
        "horizons": None
        if horizons is None
        else [_number(value) for value, _ in horizons],
        "horizon_unit": None if horizons is None else horizons[0][1],
        "gap": None if gap is None else _number(gap[0]),
        "gap_unit": None if gap is None else gap[1],
        "groups": groups,
        "report": "EstimatorReport" if scored_once else None,
        "metric": _str(effective["metric"]),
        "task": task,
        "targets": targets,
    }


def _ask(
    reason: str,
    rows: dict[str, str | None],
    *,
    version: int,
    missing: list[str] | None = None,
    candidates: list[str] | None = None,
    reference: str | None = None,
    choices: list[str] | None = None,
    full: bool = False,
) -> dict[str, Any]:
    payload: dict[str, Any] = {
        "action": "ask",
        "reason": reason,
        "version": version,
    }
    if missing is not None:
        payload["missing"] = missing
    if candidates is not None:
        payload["candidates"] = candidates
    if reference is not None:
        payload["reference"] = reference
    if choices is not None:
        payload["choices"] = choices
    if full:
        context: dict[str, str | None] = _effective(rows)
    else:
        context = {
            key: value
            for key, value in rows.items()
            if value is not None and value != ""
        }
    payload["context"] = context
    return payload


def frame_show(root: Path, *, revise: bool = False) -> dict[str, Any]:
    """Return the modelling-decisions gate for ``root``.

    Reads ``project.journal()["modelling_decisions"]`` and, when present,
    ``scratch/data_analysis/extras.json``. Does not write.
    """
    if not (root / "src").is_dir():
        return {"action": "stop", "reason": "missing_scaffold"}
    locator = project_locator(root)
    if locator is None:
        return {"action": "ask", "reason": "missing_project_locator"}

    if local_workspace_uninitialized(locator):
        rows: dict[str, str | None] = dict.fromkeys(_DECISION_KEYS, "")
        version = 0
    else:
        rows, version = _read_decisions(root)
    recorded, targets = _recorded_targets(root)
    if recorded not in _SUPPORTED_TASKS and not _str(rows["prediction_goal"]):
        payload = _ask("uncovered", rows, version=version, reference=_FALLBACK)
        payload["context"] = {"task": recorded, "targets": targets}
        return payload

    pending = [key for key in _required(rows) if not _valid(root, key, rows)]
    stale_inapplicable = [
        key
        for key in _DECISION_KEYS
        if _inapplicable(rows, key) and rows[key] is not None
    ]
    complete = not pending and not stale_inapplicable and not _conflict(rows)
    if revise and complete:
        return _ask("revise", rows, version=version, choices=list(_REVISE), full=True)

    if pending:
        questions: list[dict[str, Any]] = []
        for key in pending:
            item: dict[str, Any] = {
                "key": key,
                "reference": (
                    _FALLBACK
                    if _str(rows["prediction_goal"]) == "uncovered"
                    else _REFERENCES[key]
                ),
            }
            candidates = _candidates(root, key, rows)
            if candidates is not None:
                item["candidates"] = candidates
            questions.append(item)
        payload = _ask(
            "missing_keys",
            rows,
            version=version,
            missing=pending,
        )
        payload["questions"] = questions
        if len(questions) == 1:
            payload["reference"] = questions[0]["reference"]
            if "candidates" in questions[0]:
                payload["candidates"] = questions[0]["candidates"]
        return payload

    if stale_inapplicable:
        return _ask(
            "stale_inapplicable",
            rows,
            version=version,
            missing=stale_inapplicable,
        )

    conflict = _conflict(rows)
    if conflict == "gap_unit_mismatch":
        return _ask(
            conflict,
            rows,
            version=version,
            missing=["gap"],
            reference=_REFERENCES["gap"],
            full=True,
        )
    if conflict:
        return _ask(
            conflict,
            rows,
            version=version,
            missing=["baseline"],
            candidates=_baseline_candidates(rows),
            reference=_REFERENCES["baseline"],
            full=True,
        )

    return {
        "action": "proceed",
        "reason": "locked",
        "version": version,
        "decisions": _effective(rows),
        "translation": _translation(root, rows),
    }


def render_frame_show(root: Path, *, revise: bool = False) -> str:
    """Serialize the modelling-decisions gate as JSON."""
    return json.dumps(frame_show(root, revise=revise), indent=2) + "\n"


def _blank_keys(cell: str, rows: dict[str, str | None]) -> list[str]:
    """Return ``cell`` and the dependents a reopen must clear."""
    extra: list[str] = []
    if cell == "prediction_goal":
        extra = ["metric_role", "metric"]
        if _str(rows["prediction_goal"]) == "uncovered":
            extra.append("baseline_note")
    elif cell == "deployment":
        extra = ["horizon", "gap", "time_role", "generalize_to"]
    elif cell == "known_at_predict" and "group_mean" in _baseline_tokens(
        rows["baseline"]
    ):
        extra = ["baseline", "baseline_note"]
    elif cell == "metric_role":
        extra = ["metric"]
    elif cell == "baseline":
        extra = ["baseline_note"]
    return [cell, *extra]


def frame_set(
    root: Path,
    updates: dict[str, str | None],
    *,
    version: int,
) -> tuple[dict[str, Any], int]:
    """Write modelling-decision values, marking inapplicable fields ``None``.

    Passes ``version`` to ``project.set_modelling_decisions`` for optimistic
    concurrency. On conflict, re-reads and returns the fresh gate.
    """
    unknown = [key for key in updates if key not in _DECISION_KEY_SET]
    if unknown:
        raise ValueError(f"unknown framing cell(s): {', '.join(unknown)}")
    project = require_project(root)
    record = project.journal()["modelling_decisions"]
    merged = _normalize_values(record["values"])
    for key, value in updates.items():
        if value is None:
            merged[key] = None
        else:
            cleaned = value.strip()
            merged[key] = "" if _empty(cleaned) else cleaned
    for key in _DECISION_KEYS:
        if _inapplicable(merged, key):
            merged[key] = None
        elif merged[key] is None:
            merged[key] = ""
    try:
        stored = project.set_modelling_decisions(merged, version)
    except Exception as exc:
        if is_conflict_error(exc):
            return {
                "action": "conflict",
                "reason": "stale_version",
                "gate": frame_show(root),
            }, 1
        raise
    return {
        "action": "updated",
        "version": int(stored["version"]),
        "values": stored["values"],
        "gate": frame_show(root),
    }, 0


def frame_clear(root: Path, cell: str, *, version: int) -> tuple[dict[str, Any], int]:
    """Blank one framing cell and its dependents in the project journal.

    Writes with ``version``, the version the caller read from ``frame show``.
    On conflict, re-shows the gate.

    Raises
    ------
    ValueError
        When the cell name is unknown or the cell is already empty / inapplicable.
    """
    if cell not in _DECISION_KEY_SET:
        raise ValueError(f"unknown framing cell: {cell}")
    project = require_project(root)
    record = project.journal()["modelling_decisions"]
    if int(record["version"]) != version:
        return {
            "action": "conflict",
            "reason": "stale_version",
            "cell": cell,
            "gate": frame_show(root),
        }, 1
    rows = _normalize_values(record["values"])
    current = rows[cell]
    if current is None or _empty(current):
        raise ValueError(f"{cell} is empty")
    blanked = _blank_keys(cell, rows)
    updated = dict(rows)
    for key in blanked:
        updated[key] = ""
    for key in _DECISION_KEYS:
        if _inapplicable(updated, key):
            updated[key] = None
        elif updated[key] is None:
            updated[key] = ""
    try:
        stored = project.set_modelling_decisions(updated, version)
    except Exception as exc:
        if is_conflict_error(exc):
            return {
                "action": "conflict",
                "reason": "stale_version",
                "cell": cell,
                "gate": frame_show(root),
            }, 1
        raise
    return {
        "action": "cleared",
        "cell": cell,
        "blanked": blanked,
        "version": int(stored["version"]),
        "gate": frame_show(root),
    }, 0


def render_frame_set(
    root: Path, updates: dict[str, str | None], *, version: int
) -> tuple[str, int]:
    """Write modelling decisions and serialize the JSON payload."""
    payload, code = frame_set(root, updates, version=version)
    return json.dumps(payload, indent=2) + "\n", code


def render_frame_clear(root: Path, cell: str, *, version: int) -> tuple[str, int]:
    """Blank one framing cell and serialize the JSON payload."""
    payload, code = frame_clear(root, cell, version=version)
    return json.dumps(payload, indent=2) + "\n", code
