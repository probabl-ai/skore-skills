"""Record the data-understanding status in ``.skore`` policy.

Exploratory data analysis lives outside the skore project journal.
``data_analysis/data_analysis.md`` on disk records a completed EDA;
``.skore`` records an explicit ``skipped`` choice.
"""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path
from typing import Any

from skore_skills.policy import set_policy_value

_STATUSES = frozenset({"done", "skipped"})


def eda_stamp(root: Path, status: str, *, today: date | None = None) -> dict[str, Any]:
    """Record the data-understanding status in ``.skore``.

    ``skipped`` records ``policy.data_analysis = "skipped"`` when no
    analysis report exists on disk. ``done`` clears any stored skip
    flag (presence of ``data_analysis/data_analysis.md`` denotes done).

    Raises
    ------
    ValueError
        When ``status`` is invalid or ``skipped`` is requested while
        ``data_analysis/data_analysis.md`` already exists.
    """
    if status not in _STATUSES:
        raise ValueError("status must be done or skipped")

    recorded = (today or date.today()).isoformat()
    if status == "skipped":
        if (root / "data_analysis" / "data_analysis.md").is_file():
            raise ValueError("data analysis is present")
        set_policy_value(root, "data_analysis", "skipped")
    else:
        set_policy_value(root, "data_analysis", "none")

    return {"action": "stamped", "status": status, "recorded_on": recorded}


def render_eda_stamp(root: Path, status: str) -> str:
    """Record the data-understanding status and serialize it as JSON."""
    return json.dumps(eda_stamp(root, status), indent=2) + "\n"
