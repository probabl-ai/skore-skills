"""Tests for the experiment-notes approval context."""

from __future__ import annotations

from pathlib import Path

import skore.agent

from skore_skills.gate_context import design_context
from tests.skore_skills.conftest import configure_local_project

FILLED = """\
# dummy

## Question / hypothesis

Does the loading and fit/predict path work end to end?

## Motivation

- **Sourcing strategy:** my-pick
- **Source(s):**
  <!-- One line is enough for most cases. -->
  - first modeling turn, no prior experiment
- **Why this matters:** a structural baseline unblocks the real pipeline.

## Method

- **Files touched:** `src/pkg/pipeline.py`, `experiments/dummy.py`
- **Change versus baseline (or previous experiment):** first pipeline; a
  DummyClassifier inside the skrub DataOps declaration
- **Cross-validation:** decided at the evaluation step
- **Pipeline:** <!-- results-embed: pipeline -->

## Risks / things that could invalidate the result

- the dummy adds no predictive value; it only proves the path
- a green smoke test says nothing about generalization
- a third risk that must not be returned

## Status

- **Approved by user on:** <date or n/a>
"""

TEMPLATE = """\
# <name>

<!--
Design note for experiments/<name>.py.
-->

## Question / hypothesis

<!-- One sentence. What are we trying to learn — not just "try X". -->

## Motivation

- **Sourcing strategy:** <user | my-pick | backlog:<name>>
- **Source(s):**
  - <e.g. issue #42 / "Paper Title" (year) URL>
- **Why this matters:** <one or two sentences>

## Method

- **Files touched:** <e.g., `src/<pkg>/features.py`>
- **Change versus baseline (or previous experiment):** <prose>

## Risks / things that could invalidate the result

- <e.g., "ROC-AUC may improve via leakage">

## Status

- **Approved by user on:** <date or n/a>
"""


def _store(root: Path, name: str, notes: str) -> None:
    project = configure_local_project(root)
    skore.agent.create_experiment(
        project, name, "Question?", status="backlog", notes=notes
    )


def test_filled_note_returns_every_field(tmp_path: Path) -> None:
    _store(tmp_path, "dummy", FILLED)

    context = design_context(tmp_path, "dummy")

    assert context == {
        "name": "dummy",
        "question": "Does the loading and fit/predict path work end to end?",
        "source": "first modeling turn, no prior experiment",
        "files_touched": "`src/pkg/pipeline.py`, `experiments/dummy.py`",
        "change": (
            "first pipeline; a DummyClassifier inside the skrub DataOps declaration"
        ),
        "risks": [
            "the dummy adds no predictive value; it only proves the path",
            "a green smoke test says nothing about generalization",
        ],
    }


def test_unfilled_template_returns_empty_fields(tmp_path: Path) -> None:
    _store(tmp_path, "next-exp", TEMPLATE)

    context = design_context(tmp_path, "next-exp")

    assert context == {
        "name": "next-exp",
        "question": "",
        "source": "",
        "files_touched": "",
        "change": "",
        "risks": [],
    }


def test_missing_sections_return_empty_fields(tmp_path: Path) -> None:
    _store(
        tmp_path,
        "partial",
        "# partial\n\n## Status\n\n- **Approved by user on:** <date or n/a>\n",
    )

    context = design_context(tmp_path, "partial")

    assert context == {
        "name": "partial",
        "question": "",
        "source": "",
        "files_touched": "",
        "change": "",
        "risks": [],
    }


def test_comment_only_question_is_not_prose(tmp_path: Path) -> None:
    _store(
        tmp_path,
        "commented",
        "## Question / hypothesis\n\n<!-- One sentence. -->\n\n"
        "## Method\n\n- **Files touched:** `src/pkg/data.py`\n",
    )

    context = design_context(tmp_path, "commented")

    assert context["question"] == ""
    assert context["files_touched"] == "`src/pkg/data.py`"


def test_missing_note_returns_empty_context(tmp_path: Path) -> None:
    configure_local_project(tmp_path)
    context = design_context(tmp_path, "absent")

    assert context == {
        "name": "",
        "question": "",
        "source": "",
        "files_touched": "",
        "change": "",
        "risks": [],
    }
