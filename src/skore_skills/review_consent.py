"""Decide whether an audit runs for this experiment name."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def review_consent(root: Path, name: str) -> dict[str, Any]:
    """Return the audit gate for experiment ``name``.

    Filesystem only: ``report.html`` and the audit digest. Does not
    open a skore Project or run checks.
    """
    cleaned = name.strip()
    if not cleaned:
        raise ValueError("name is required")

    report = root / "scratch" / "results" / cleaned / "report.html"
    if not report.is_file():
        return {
            "name": cleaned,
            "action": "stop",
            "reason": "report_html_missing",
        }

    digest = root / "scratch" / "audit" / cleaned / "audit.md"
    if digest.is_file():
        return {"name": cleaned, "action": "proceed", "reason": "digest_present"}

    return {
        "name": cleaned,
        "action": "audit",
        "reason": "digest_missing",
    }


def render_review_consent(root: Path, name: str) -> str:
    """Serialize the review-consent gate as JSON."""
    return json.dumps(review_consent(root, name), indent=2) + "\n"
