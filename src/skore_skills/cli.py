"""Command-line interface for ``skore_skills``."""

from __future__ import annotations

import os
from collections.abc import Callable
from pathlib import Path
from typing import Any

import click

from skore_skills import __version__
from skore_skills.api import get_symbol, package_version
from skore_skills.check import render_workspace_check
from skore_skills.design_consent import render_design_consent
from skore_skills.evaluate_consent import render_evaluate_consent
from skore_skills.frame import render_frame_show
from skore_skills.model_choices import render_model_choices
from skore_skills.policy import LOOP_STAGES
from skore_skills.review_consent import render_review_consent
from skore_skills.status import render_status


def _reexec_library_command(argv: list[str]) -> None:
    """Enter the composed project env for in-process library commands."""
    from skore_skills.env import reexec_in_dev

    code = reexec_in_dev(Path.cwd(), argv=argv)
    if code is not None:
        raise SystemExit(code)


def _reexec_if_skore_missing(argv: list[str]) -> None:
    """Enter the composed project env when ``skore`` is needed and missing."""
    from skore_skills.project import project_locator, skore_is_available

    if skore_is_available() or project_locator(Path.cwd()) is None:
        return
    _reexec_library_command(argv)


def _read_text_or_file(
    text: str | None, file_path: Path | None, label: str
) -> str | None:
    if text is not None and file_path is not None:
        raise click.UsageError(f"choose at most one of --{label} or --{label}-file")
    if file_path is not None:
        return file_path.read_text(encoding="utf-8")
    return text


def _emit_json_result(payload: dict[str, Any], code: int) -> None:
    from skore_skills.journal import render_json

    click.echo(render_json(payload), nl=False)
    if code:
        raise SystemExit(code)


def _emit_git(load: Callable[[], tuple[dict[str, Any], int]]) -> None:
    """Print a git command payload and exit when its code is non-zero."""
    from skore_skills.git import render_git_json

    try:
        payload, code = load()
    except ValueError as exc:
        raise click.ClickException(str(exc)) from exc
    click.echo(render_git_json(payload), nl=False)
    if code:
        raise SystemExit(code)


@click.group()
@click.version_option(version=__version__, prog_name="skore-skills")
def cli() -> None:
    """Deterministic helpers for Probabl ML skills.

    Invoke as ``python -m skore_skills``.
    """


@cli.group("cells")
def cells_group() -> None:
    """Execute jupytext percent-format ``# %%`` files."""


@cells_group.command("run")
@click.argument("src", type=click.Path(exists=True, dir_okay=False, path_type=Path))
@click.argument(
    "dst",
    type=click.Path(dir_okay=False, path_type=Path),
    required=False,
)
def cells_run(src: Path, dst: Path | None) -> None:
    """Stream a markdown digest of each cell to stdout.

    When ``DST`` is given, also write the digest to that path.
    """
    from skore_skills.cells import run

    forwarded = ["cells", "run", os.fspath(src)]
    if dst is not None:
        forwarded.append(os.fspath(dst))
    _reexec_library_command(forwarded)
    run(src, dst)


@cli.group("notebook")
def notebook_group() -> None:
    """Write notebooks from percent-format ``# %%`` files."""


@notebook_group.command("convert")
@click.argument("src", type=click.Path(dir_okay=False, path_type=Path))
@click.option(
    "--out",
    type=click.Path(dir_okay=False, path_type=Path),
    help="Destination .ipynb (default: same stem next to SRC).",
)
@click.option(
    "--html",
    is_flag=True,
    help="Also write <stem>.nb.html next to SRC.",
)
@click.option(
    "--digest",
    type=click.Path(dir_okay=False, path_type=Path),
    help="Also write the executed cells as a Markdown digest.",
)
def notebook_convert(
    src: Path, out: Path | None, html: bool, digest: Path | None
) -> None:
    """Execute SRC with nbclient and write an .ipynb with outputs."""
    from skore_skills.notebook import convert

    forwarded = ["notebook", "convert", os.fspath(src)]
    if out is not None:
        forwarded.extend(["--out", os.fspath(out)])
    if html:
        forwarded.append("--html")
    if digest is not None:
        forwarded.extend(["--digest", os.fspath(digest)])
    _reexec_library_command(forwarded)
    try:
        dest = convert(src, out, html=html, digest=digest)
    except (ImportError, FileNotFoundError, OSError) as exc:
        raise click.ClickException(str(exc)) from exc
    except Exception as exc:
        raise click.ClickException(str(exc)) from exc
    click.echo(str(dest))


@notebook_group.command("fill")
@click.argument("src", type=click.Path(dir_okay=False, path_type=Path))
@click.option(
    "--out",
    type=click.Path(dir_okay=False, path_type=Path),
    help="Destination .ipynb (default: same stem next to SRC).",
)
@click.option(
    "--html",
    is_flag=True,
    help="Also write <stem>.nb.html next to SRC.",
)
def notebook_fill(src: Path, out: Path | None, html: bool) -> None:
    """Write an .ipynb with empty outputs. Does not execute SRC."""
    from skore_skills.notebook import fill

    forwarded = ["notebook", "fill", os.fspath(src)]
    if out is not None:
        forwarded.extend(["--out", os.fspath(out)])
    if html:
        forwarded.append("--html")
    _reexec_library_command(forwarded)
    try:
        dest = fill(src, out, html=html)
    except (ImportError, FileNotFoundError, OSError) as exc:
        raise click.ClickException(str(exc)) from exc
    except Exception as exc:
        raise click.ClickException(str(exc)) from exc
    click.echo(str(dest))


@cli.group("site")
def site_group() -> None:
    """Initialize and build an offline MkDocs documentation site."""


@site_group.command("init")
@click.option(
    "--force",
    is_flag=True,
    help="Accepted for compatibility; init only updates .gitignore.",
)
def site_init(force: bool) -> None:
    """Ignore _build/ and html/. Does not write a user mkdocs.yml."""
    from skore_skills.site import init_site

    forwarded = ["site", "init"]
    if force:
        forwarded.append("--force")
    _reexec_library_command(forwarded)
    try:
        dest = init_site(Path.cwd(), force=force)
    except ValueError as exc:
        raise click.ClickException(str(exc)) from exc
    click.echo(str(dest))


@site_group.command("build")
@click.option(
    "--if-stale",
    is_flag=True,
    help="Skip MkDocs when all site inputs already match the built output.",
)
def site_build(if_stale: bool) -> None:
    """Package Markdown and existing companions into ``html/``."""
    from skore_skills.site import build_site

    forwarded = ["site", "build"]
    if if_stale:
        forwarded.append("--if-stale")
    _reexec_library_command(forwarded)
    try:
        click.echo(build_site(Path.cwd(), if_stale=if_stale))
    except (ValueError, FileNotFoundError, RuntimeError) as exc:
        raise click.ClickException(str(exc)) from exc


@cli.group("api")
def api_group() -> None:
    """Look up public symbols in the running interpreter."""


@api_group.command("get")
@click.argument("symbols", nargs=-1, required=True, metavar="SYMBOL...")
def api_get(symbols: tuple[str, ...]) -> None:
    """Print signature cards and cache them under ``scratch/api/``."""
    _reexec_library_command(["api", "get", *symbols])
    try:
        for symbol in symbols:
            click.echo(get_symbol(symbol), nl=False)
    except ImportError as exc:
        raise click.ClickException(str(exc)) from exc
    except LookupError as exc:
        raise click.ClickException(str(exc)) from exc


@api_group.command("version")
@click.argument("package")
def api_version(package: str) -> None:
    """Print the installed version of ``PACKAGE``."""
    _reexec_library_command(["api", "version", package])
    try:
        click.echo(package_version(package))
    except ImportError as exc:
        raise click.ClickException(str(exc)) from exc


@cli.command("status")
@click.option(
    "--format",
    "fmt",
    type=click.Choice(["json", "text"], case_sensitive=False),
    default="json",
    show_default=True,
)
def status_cmd(fmt: str) -> None:
    """Print a read-only JSON snapshot of the current workspace."""
    _reexec_if_skore_missing(["status", "--format", fmt])
    click.echo(render_status(Path.cwd(), fmt.lower()), nl=False)


@cli.group("triage")
def triage_group() -> None:
    """Inspect the deterministic triage entry board."""


@triage_group.command("choices")
def triage_choices_cmd() -> None:
    """Print the installed entry board as JSON."""
    from skore_skills.triage_choices import render_triage_choices

    _reexec_if_skore_missing(["triage", "choices"])
    try:
        click.echo(render_triage_choices(Path.cwd()), nl=False)
    except ValueError as exc:
        raise click.UsageError(str(exc)) from exc


@cli.group("model")
def model_group() -> None:
    """Inspect deterministic model-workflow choices."""


@model_group.command("choices")
def model_choices_cmd() -> None:
    """Print the available model-entry choices as JSON."""
    _reexec_if_skore_missing(["model", "choices"])
    click.echo(render_model_choices(Path.cwd()), nl=False)


@cli.group("evaluate")
def evaluate_group() -> None:
    """Inspect deterministic evaluate-workflow gates."""


@evaluate_group.command("consent")
@click.option("--name", required=True, help="Experiment name, e.g. baseline.")
def evaluate_consent_cmd(name: str) -> None:
    """Print whether evaluation consent is required as JSON."""
    _reexec_if_skore_missing(["evaluate", "consent", "--name", name])
    try:
        click.echo(render_evaluate_consent(Path.cwd(), name), nl=False)
    except ValueError as exc:
        raise click.UsageError(str(exc)) from exc


@cli.group("review")
def review_group() -> None:
    """Inspect deterministic review-workflow gates."""


@review_group.command("choices")
def review_choices_cmd() -> None:
    """Print the stored-choice board as JSON. Does not write."""
    from skore_skills.review_choices import render_review_choices

    _reexec_if_skore_missing(["review", "choices"])
    try:
        click.echo(render_review_choices(Path.cwd()), nl=False)
    except ValueError as exc:
        raise click.UsageError(str(exc)) from exc


@review_group.command("consent")
@click.option("--name", required=True, help="Experiment name, e.g. baseline.")
def review_consent_cmd(name: str) -> None:
    """Print whether to audit this experiment, as JSON."""
    try:
        click.echo(render_review_consent(Path.cwd(), name), nl=False)
    except ValueError as exc:
        raise click.UsageError(str(exc)) from exc


@cli.group("frame")
def frame_group() -> None:
    """Inspect and update the modelling-decisions gate."""


@frame_group.command("show")
@click.option(
    "--revise",
    is_flag=True,
    help="Ask to edit a complete block instead of proceeding.",
)
def frame_show_cmd(revise: bool) -> None:
    """Print the next modelling-decisions gate as JSON."""
    forwarded = ["frame", "show"]
    if revise:
        forwarded.append("--revise")
    _reexec_if_skore_missing(forwarded)
    click.echo(render_frame_show(Path.cwd(), revise=revise), nl=False)


@frame_group.command("set")
@click.option(
    "--version",
    required=True,
    type=int,
    help="Version read from ``frame show`` for optimistic concurrency.",
)
@click.argument("pairs", nargs=-1, required=True, metavar="KEY=VALUE...")
def frame_set_cmd(version: int, pairs: tuple[str, ...]) -> None:
    """Write modelling-decision KEY=VALUE pairs, setting inapplicable cells to null."""
    from skore_skills.frame import render_frame_set

    _reexec_if_skore_missing(["frame", "set", "--version", str(version), *pairs])
    updates: dict[str, str | None] = {}
    for pair in pairs:
        if "=" not in pair:
            raise click.UsageError(f"expected KEY=VALUE, got {pair!r}")
        key, raw = pair.split("=", 1)
        cleaned_key = key.strip()
        if not cleaned_key:
            raise click.UsageError(f"empty key in {pair!r}")
        updates[cleaned_key] = None if raw.strip().lower() == "null" else raw
    try:
        text, code = render_frame_set(Path.cwd(), updates, version=version)
    except ValueError as exc:
        raise click.UsageError(str(exc)) from exc
    click.echo(text, nl=False)
    if code:
        raise SystemExit(code)


@frame_group.command("clear")
@click.option("--cell", required=True, help="Framing cell key to blank, e.g. metric.")
@click.option(
    "--version",
    type=int,
    default=None,
    help="Version read from ``frame show`` for optimistic concurrency.",
)
def frame_clear_cmd(cell: str, version: int | None) -> None:
    """Blank one framing cell and its dependents, then print JSON."""
    from skore_skills.frame import render_frame_clear

    forwarded = ["frame", "clear", "--cell", cell]
    if version is not None:
        forwarded.extend(["--version", str(version)])
    _reexec_if_skore_missing(forwarded)
    try:
        text, code = render_frame_clear(Path.cwd(), cell, version=version)
    except ValueError as exc:
        raise click.UsageError(str(exc)) from exc
    click.echo(text, nl=False)
    if code:
        raise SystemExit(code)


@cli.group("design")
def design_group() -> None:
    """Inspect deterministic design-note gates."""


@design_group.command("consent")
@click.option("--name", required=True, help="Experiment name, e.g. target-encoding.")
def design_consent_cmd(name: str) -> None:
    """Print whether design approval is required as JSON."""
    _reexec_if_skore_missing(["design", "consent", "--name", name])
    try:
        click.echo(render_design_consent(Path.cwd(), name), nl=False)
    except ValueError as exc:
        raise click.UsageError(str(exc)) from exc


@design_group.command("approve")
@click.option("--name", required=True, help="Experiment name, e.g. target-encoding.")
@click.option(
    "--version",
    type=int,
    default=None,
    help="Version read from ``design consent`` for optimistic concurrency.",
)
def design_approve_cmd(name: str, version: int | None) -> None:
    """Stamp Approved by user on in experiment notes, then print JSON."""
    from skore_skills.design_consent import render_design_approve

    forwarded = ["design", "approve", "--name", name]
    if version is not None:
        forwarded.extend(["--version", str(version)])
    _reexec_if_skore_missing(forwarded)
    try:
        text, code = render_design_approve(Path.cwd(), name, version=version)
    except ValueError as exc:
        raise click.UsageError(str(exc)) from exc
    click.echo(text, nl=False)
    if code:
        raise SystemExit(code)


@cli.group("journal")
def journal_group() -> None:
    """Read and update project-level skore journal records."""


@journal_group.command("show")
def journal_show_cmd() -> None:
    """Print the project objective, context, and modelling decisions as JSON."""
    from skore_skills.journal import journal_show, render_json

    _reexec_if_skore_missing(["journal", "show"])
    try:
        click.echo(render_json(journal_show(Path.cwd())), nl=False)
    except ValueError as exc:
        raise click.ClickException(str(exc)) from exc


@journal_group.command("objective")
@click.option("--version", required=True, type=int, help="Current objective version.")
@click.option("--text", default=None, help="Objective text.")
@click.option(
    "--file",
    "file_path",
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    default=None,
    help="Read objective text from a file.",
)
def journal_objective_cmd(
    version: int, text: str | None, file_path: Path | None
) -> None:
    """Write the project objective with version check."""
    from skore_skills.journal import journal_set_objective

    forwarded = ["journal", "objective", "--version", str(version)]
    if text is not None:
        forwarded.extend(["--text", text])
    if file_path is not None:
        forwarded.extend(["--file", os.fspath(file_path)])
    _reexec_if_skore_missing(forwarded)
    body = _read_text_or_file(text, file_path, "text")
    if body is None:
        raise click.UsageError("provide --text or --file")
    try:
        payload, code = journal_set_objective(Path.cwd(), body, version)
    except ValueError as exc:
        raise click.ClickException(str(exc)) from exc
    _emit_json_result(payload, code)


@journal_group.command("context")
@click.option("--version", required=True, type=int, help="Current context version.")
@click.option("--text", default=None, help="Context markdown.")
@click.option(
    "--file",
    "file_path",
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    default=None,
    help="Read context markdown from a file.",
)
def journal_context_cmd(version: int, text: str | None, file_path: Path | None) -> None:
    """Write the project context with version check."""
    from skore_skills.journal import journal_set_context

    forwarded = ["journal", "context", "--version", str(version)]
    if text is not None:
        forwarded.extend(["--text", text])
    if file_path is not None:
        forwarded.extend(["--file", os.fspath(file_path)])
    _reexec_if_skore_missing(forwarded)
    body = _read_text_or_file(text, file_path, "text")
    if body is None:
        raise click.UsageError("provide --text or --file")
    try:
        payload, code = journal_set_context(Path.cwd(), body, version)
    except ValueError as exc:
        raise click.ClickException(str(exc)) from exc
    _emit_json_result(payload, code)


@cli.group("experiment")
def experiment_group() -> None:
    """Create, inspect, and transition project experiments."""


@experiment_group.command("list")
@click.option(
    "--status",
    type=click.Choice(
        ["aside", "discarded", "backlog", "running", "history", "abandoned"],
        case_sensitive=True,
    ),
    default=None,
    help="Filter experiments by status.",
)
def experiment_list_cmd(status: str | None) -> None:
    """Print project experiments as JSON."""
    from skore_skills.journal import experiment_list, render_json

    forwarded = ["experiment", "list"]
    if status is not None:
        forwarded.extend(["--status", status])
    _reexec_if_skore_missing(forwarded)
    try:
        click.echo(render_json(experiment_list(Path.cwd(), status=status)), nl=False)
    except ValueError as exc:
        raise click.ClickException(str(exc)) from exc


@experiment_group.command("show")
@click.option("--name", required=True, help="Experiment name.")
def experiment_show_cmd(name: str) -> None:
    """Print one experiment record as JSON."""
    from skore_skills.journal import experiment_show

    _reexec_if_skore_missing(["experiment", "show", "--name", name])
    try:
        payload, code = experiment_show(Path.cwd(), name)
    except ValueError as exc:
        raise click.ClickException(str(exc)) from exc
    _emit_json_result(payload, code)


@experiment_group.command("template")
@click.option("--name", required=True, help="Experiment name.")
@click.option("--question", default=None, help="Optional one-line question.")
def experiment_template_cmd(name: str, question: str | None) -> None:
    """Print the experiment notes template rendered for NAME."""
    from skore_skills.journal import render_experiment_template

    try:
        click.echo(render_experiment_template(name, question), nl=False)
    except ValueError as exc:
        raise click.UsageError(str(exc)) from exc


@experiment_group.command("create")
@click.option("--name", required=True, help="Unique experiment slug (no NN_ prefix).")
@click.option("--question", required=True, help="One-line experiment question.")
@click.option(
    "--status",
    type=click.Choice(["aside", "backlog"], case_sensitive=True),
    default="aside",
    show_default=True,
)
@click.option("--notes", default=None, help="Initial experiment notes.")
@click.option(
    "--notes-file",
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    default=None,
    help="Read initial notes from a file.",
)
@click.option(
    "--template",
    is_flag=True,
    help="Initialize notes from the experiment design template.",
)
@click.option("--source-id", default=None, help="Source report or experiment UUID.")
@click.option("--check-code", default=None, help="Skore check code that raised this.")
def experiment_create_cmd(
    name: str,
    question: str,
    status: str,
    notes: str | None,
    notes_file: Path | None,
    template: bool,
    source_id: str | None,
    check_code: str | None,
) -> None:
    """Create a new experiment record in the project."""
    from skore_skills.journal import experiment_create

    forwarded = [
        "experiment",
        "create",
        "--name",
        name,
        "--question",
        question,
        "--status",
        status,
    ]
    if notes is not None:
        forwarded.extend(["--notes", notes])
    if notes_file is not None:
        forwarded.extend(["--notes-file", os.fspath(notes_file)])
    if template:
        forwarded.append("--template")
    if source_id is not None:
        forwarded.extend(["--source-id", source_id])
    if check_code is not None:
        forwarded.extend(["--check-code", check_code])
    _reexec_if_skore_missing(forwarded)
    body = _read_text_or_file(notes, notes_file, "notes")
    try:
        payload, code = experiment_create(
            Path.cwd(),
            name,
            question,
            status=status,
            notes=body,
            template=template,
            source_id=source_id,
            check_code=check_code,
        )
    except ValueError as exc:
        raise click.ClickException(str(exc)) from exc
    _emit_json_result(payload, code)


@experiment_group.command("decide")
@click.option("--name", required=True, help="Experiment name.")
@click.option(
    "--status",
    required=True,
    type=click.Choice(["aside", "discarded"], case_sensitive=True),
)
@click.option("--version", type=int, default=None, help="Expected record version.")
def experiment_decide_cmd(name: str, status: str, version: int | None) -> None:
    """Move an experiment between ``aside`` and ``discarded``."""
    from skore_skills.journal import experiment_decide

    forwarded = ["experiment", "decide", "--name", name, "--status", status]
    if version is not None:
        forwarded.extend(["--version", str(version)])
    _reexec_if_skore_missing(forwarded)
    try:
        payload, code = experiment_decide(Path.cwd(), name, status, version=version)
    except ValueError as exc:
        raise click.ClickException(str(exc)) from exc
    _emit_json_result(payload, code)


@experiment_group.command("promote")
@click.option("--name", required=True, help="Experiment name.")
@click.option("--notes", default=None, help="Optional notes to store on promote.")
@click.option(
    "--notes-file",
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    default=None,
    help="Read optional notes from a file.",
)
@click.option("--version", type=int, default=None, help="Expected record version.")
def experiment_promote_cmd(
    name: str, notes: str | None, notes_file: Path | None, version: int | None
) -> None:
    """Promote an ``aside`` experiment to ``backlog``."""
    from skore_skills.journal import experiment_promote

    forwarded = ["experiment", "promote", "--name", name]
    if notes is not None:
        forwarded.extend(["--notes", notes])
    if notes_file is not None:
        forwarded.extend(["--notes-file", os.fspath(notes_file)])
    if version is not None:
        forwarded.extend(["--version", str(version)])
    _reexec_if_skore_missing(forwarded)
    body = _read_text_or_file(notes, notes_file, "notes")
    try:
        payload, code = experiment_promote(
            Path.cwd(), name, notes=body, version=version
        )
    except ValueError as exc:
        raise click.ClickException(str(exc)) from exc
    _emit_json_result(payload, code)


@experiment_group.command("notes")
@click.option("--name", required=True, help="Experiment name.")
@click.option("--text", default=None, help="Replacement notes text.")
@click.option(
    "--file",
    "file_path",
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    default=None,
    help="Read replacement notes from a file.",
)
@click.option("--append", default=None, help="Markdown text to append to notes.")
@click.option(
    "--append-file",
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    default=None,
    help="Read markdown text to append from a file.",
)
@click.option("--version", type=int, default=None, help="Expected record version.")
def experiment_notes_cmd(
    name: str,
    text: str | None,
    file_path: Path | None,
    append: str | None,
    append_file: Path | None,
    version: int | None,
) -> None:
    """Replace or append to an experiment's notes."""
    from skore_skills.journal import experiment_update_notes

    forwarded = ["experiment", "notes", "--name", name]
    if text is not None:
        forwarded.extend(["--text", text])
    if file_path is not None:
        forwarded.extend(["--file", os.fspath(file_path)])
    if append is not None:
        forwarded.extend(["--append", append])
    if append_file is not None:
        forwarded.extend(["--append-file", os.fspath(append_file)])
    if version is not None:
        forwarded.extend(["--version", str(version)])
    _reexec_if_skore_missing(forwarded)
    body = _read_text_or_file(text, file_path, "text")
    extra = _read_text_or_file(append, append_file, "append")
    if (body is None) == (extra is None):
        raise click.UsageError(
            "provide exactly one of --text/--file or --append/--append-file"
        )
    try:
        payload, code = experiment_update_notes(
            Path.cwd(), name, text=body, append=extra, version=version
        )
    except ValueError as exc:
        raise click.ClickException(str(exc)) from exc
    _emit_json_result(payload, code)


@experiment_group.command("start")
@click.option("--name", required=True, help="Experiment name.")
@click.option("--version", type=int, default=None, help="Expected record version.")
def experiment_start_cmd(name: str, version: int | None) -> None:
    """Move a ``backlog`` experiment to ``running``."""
    from skore_skills.journal import experiment_start

    forwarded = ["experiment", "start", "--name", name]
    if version is not None:
        forwarded.extend(["--version", str(version)])
    _reexec_if_skore_missing(forwarded)
    try:
        payload, code = experiment_start(Path.cwd(), name, version=version)
    except ValueError as exc:
        raise click.ClickException(str(exc)) from exc
    _emit_json_result(payload, code)


@experiment_group.command("release")
@click.option("--name", required=True, help="Experiment name.")
@click.option("--version", type=int, default=None, help="Expected record version.")
def experiment_release_cmd(name: str, version: int | None) -> None:
    """Release a ``running`` experiment back to ``backlog``."""
    from skore_skills.journal import experiment_release

    forwarded = ["experiment", "release", "--name", name]
    if version is not None:
        forwarded.extend(["--version", str(version)])
    _reexec_if_skore_missing(forwarded)
    try:
        payload, code = experiment_release(Path.cwd(), name, version=version)
    except ValueError as exc:
        raise click.ClickException(str(exc)) from exc
    _emit_json_result(payload, code)


@experiment_group.command("abandon")
@click.option("--name", required=True, help="Experiment name.")
@click.option("--reason", required=True, help="Reason the experiment was dropped.")
@click.option("--version", type=int, default=None, help="Expected record version.")
def experiment_abandon_cmd(name: str, reason: str, version: int | None) -> None:
    """Abandon a ``running`` experiment with ``--reason``."""
    from skore_skills.journal import experiment_abandon

    forwarded = ["experiment", "abandon", "--name", name, "--reason", reason]
    if version is not None:
        forwarded.extend(["--version", str(version)])
    _reexec_if_skore_missing(forwarded)
    try:
        payload, code = experiment_abandon(Path.cwd(), name, reason, version=version)
    except ValueError as exc:
        raise click.ClickException(str(exc)) from exc
    _emit_json_result(payload, code)


@cli.group("eda")
def eda_group() -> None:
    """Record the data-understanding status in ``.skore``."""


@eda_group.command("stamp")
@click.option(
    "--status",
    required=True,
    type=click.Choice(["done", "skipped"]),
    help="Data-understanding status to record.",
)
def eda_stamp_cmd(status: str) -> None:
    """Record the data-understanding status in ``.skore``, then print JSON."""
    from skore_skills.eda import render_eda_stamp

    try:
        click.echo(render_eda_stamp(Path.cwd(), status), nl=False)
    except ValueError as exc:
        raise click.UsageError(str(exc)) from exc


@cli.group("smoke")
def smoke_group() -> None:
    """Run the per-experiment smoke pytest gate."""


@smoke_group.command("run")
@click.option("--name", required=True, help="Experiment name, e.g. baseline.")
def smoke_run_cmd(name: str) -> None:
    """Stream pytest for ``tests/smoke/test_<name>.py``, then print JSON."""
    from skore_skills.smoke import render_smoke, run_smoke

    forwarded = ["smoke", "run", "--name", name]
    _reexec_library_command(forwarded)
    try:
        payload, code = run_smoke(Path.cwd(), name)
    except ValueError as exc:
        raise click.UsageError(str(exc)) from exc
    click.echo(render_smoke(payload), nl=False)
    if code:
        raise SystemExit(code)


@cli.group("audit")
def audit_group() -> None:
    """Deterministic audit-digest helpers."""


@audit_group.command("finding")
@click.argument(
    "digest",
    required=False,
    type=click.Path(dir_okay=False, path_type=Path),
)
@click.option(
    "--name", help="Use scratch/audit/<name>/audit.md when DIGEST is omitted."
)
def audit_finding_cmd(digest: Path | None, name: str | None) -> None:
    """Print G-AUDIT-FINDING JSON from a digest. Does not open the Project."""
    from skore_skills.audit_finding import (
        audit_finding,
        default_digest,
        render_audit_finding,
    )

    if digest is not None:
        path = digest
    elif not name:
        raise click.UsageError("provide DIGEST or --name")
    else:
        path = default_digest(Path.cwd(), name.strip())
    click.echo(render_audit_finding(audit_finding(path)), nl=False)
    if not path.is_file():
        raise SystemExit(1)


@cli.group("loop")
def loop_group() -> None:
    """Filesystem close-gates for evaluate, audit, and notebooks."""


@loop_group.command("artifacts")
@click.option("--name", required=True, help="Experiment name, e.g. baseline.")
def loop_artifacts_cmd(name: str) -> None:
    """Print which close step is due from files on disk."""
    from skore_skills.loop import loop_artifacts, render_loop

    try:
        payload = loop_artifacts(Path.cwd(), name)
    except ValueError as exc:
        raise click.UsageError(str(exc)) from exc
    click.echo(render_loop(payload), nl=False)
    if payload["action"] == "stop":
        raise SystemExit(1)


@loop_group.command("locator")
@click.option("--name", required=True, help="Experiment name, e.g. baseline.")
def loop_locator_cmd(name: str) -> None:
    """Print the persisted-report locator from scratch or the audit file."""
    from skore_skills.loop import loop_locator, render_loop

    try:
        payload = loop_locator(Path.cwd(), name)
    except ValueError as exc:
        raise click.UsageError(str(exc)) from exc
    click.echo(render_loop(payload), nl=False)


@loop_group.command("notebooks")
@click.option("--name", required=True, help="Experiment name, e.g. baseline.")
def loop_notebooks_cmd(name: str) -> None:
    """Print whether notebook convert is still due for ``name``."""
    from skore_skills.loop import loop_notebooks, render_loop

    try:
        payload = loop_notebooks(Path.cwd(), name)
    except ValueError as exc:
        raise click.UsageError(str(exc)) from exc
    click.echo(render_loop(payload), nl=False)


@cli.group("check")
def check_group() -> None:
    """Yes/no checks over workspace facts."""


@check_group.command("workspace")
@click.option(
    "--format",
    "fmt",
    type=click.Choice(["json", "text"], case_sensitive=False),
    default="json",
    show_default=True,
)
def check_workspace(fmt: str) -> None:
    """Exit 1 if the tree is not scaffolded (no ``src/``)."""
    text, code = render_workspace_check(Path.cwd(), fmt.lower())
    click.echo(text, nl=False)
    if code:
        raise SystemExit(code)


@cli.command("scaffold")
@click.option(
    "--package",
    "package_name",
    required=True,
    help="Snake-case import name for a full scaffold.",
)
@click.option(
    "--force",
    is_flag=True,
    help="Overwrite existing scaffold files.",
)
def scaffold_cmd(
    package_name: str,
    force: bool,
) -> None:
    """Copy full-workspace templates into the current directory."""
    from skore_skills.scaffold import scaffold

    try:
        written = scaffold(Path.cwd(), package_name, force=force)
    except ValueError as exc:
        raise click.ClickException(str(exc)) from exc
    for path in written:
        click.echo(str(path))


@cli.command("style")
@click.argument(
    "paths",
    nargs=-1,
    type=click.Path(path_type=Path),
)
@click.option(
    "--init",
    "initialize",
    is_flag=True,
    help="Write [tool.ruff] into pyproject.toml when it is missing.",
)
def style_cmd(paths: tuple[Path, ...], initialize: bool) -> None:
    """Run ruff check --fix then format on defaults or PATHS.

    Default globs: ``src/``, ``experiments/``, ``audit/``, ``data_analysis/``,
    top-level ``*.py``. ``--init`` without PATHS only writes ``[tool.ruff]``.
    """
    from skore_skills.style import initialize_style, run_style

    forwarded = ["style"]
    if initialize:
        forwarded.append("--init")
    forwarded.extend(os.fspath(path) for path in paths)
    _reexec_library_command(forwarded)
    if initialize:
        created = initialize_style(Path.cwd())
        click.echo(
            "wrote [tool.ruff] in pyproject.toml"
            if created
            else "ruff already configured"
        )
        if not paths:
            return

    def warn(message: str) -> None:
        click.echo(message, err=True)

    try:
        code = run_style(Path.cwd(), paths, warn=warn)
    except FileNotFoundError as exc:
        raise click.ClickException(str(exc)) from exc
    if code:
        raise SystemExit(code)


@cli.group("env")
def env_group() -> None:
    """Detect the env manager and print install commands."""


@env_group.command("detect")
def env_detect() -> None:
    """Print JSON evidence; exit non-zero when two managers are visible."""
    import json

    from skore_skills.env import detect

    payload = detect(Path.cwd())
    click.echo(json.dumps(payload, indent=2))
    if payload["ambiguous"]:
        raise SystemExit(1)


@env_group.command("add")
@click.argument("packages", nargs=-1, required=False)
@click.option(
    "--execute",
    is_flag=True,
    help="Run the install command instead of printing it.",
)
@click.option(
    "--feature",
    "--group",
    "feature",
    help="Manager feature/group (pixi --feature, uv/poetry --group).",
)
@click.option(
    "--editable",
    is_flag=True,
    help="Editable install of the workspace package (src/).",
)
def env_add(
    packages: tuple[str, ...],
    execute: bool,
    feature: str | None,
    editable: bool,
) -> None:
    """Print (or run) the manager-specific add command."""
    from skore_skills.env import add_packages

    text, code = add_packages(
        Path.cwd(),
        list(packages),
        execute=execute,
        feature=feature,
        editable=editable,
    )
    click.echo(text, nl=False)
    if code:
        raise SystemExit(code)


@env_group.command("add-skore")
@click.option(
    "--mode",
    type=click.Choice(["local", "hub", "mlflow"], case_sensitive=True),
    help="Override the recorded destination. Omit to follow it.",
)
@click.option(
    "--execute",
    is_flag=True,
    help="Run the install command instead of printing it.",
)
def env_add_skore(mode: str | None, execute: bool) -> None:
    """Print or run the manager-aware Skore install command."""
    from skore_skills.env import add_skore, resolve_add_skore_mode

    try:
        resolved = resolve_add_skore_mode(Path.cwd(), mode)
    except ValueError as exc:
        raise click.ClickException(str(exc)) from exc
    text, code = add_skore(Path.cwd(), resolved, execute=execute)
    click.echo(text, nl=False)
    if code:
        raise SystemExit(code)


@env_group.command("sync")
@click.option(
    "--execute",
    is_flag=True,
    help="Run the sync command instead of printing it.",
)
def env_sync(execute: bool) -> None:
    """Print (or run) the post-init install/sync command."""
    from skore_skills.env import sync_environment

    text, code = sync_environment(Path.cwd(), execute=execute)
    click.echo(text, nl=False)
    if code:
        raise SystemExit(code)


@env_group.command("route")
@click.argument("package")
def env_route(package: str) -> None:
    """Print JSON scope for a package (default, agent, ask, or refuse)."""
    import json

    from skore_skills.env import route_package

    payload = route_package(package)
    if payload["scope"] == "refuse":
        click.echo(payload["message"])
        raise SystemExit(1)
    click.echo(json.dumps(payload, indent=2))


@env_group.command("stack")
def env_stack() -> None:
    """Print the packaged canonical-package policy as JSON."""
    import json

    from skore_skills.env import load_stack_policy

    click.echo(json.dumps(load_stack_policy(), indent=2))


@env_group.command("graphviz")
@click.option(
    "--execute",
    is_flag=True,
    help="Install conda Graphviz when possible and verify SVG rendering.",
)
def env_graphviz(execute: bool) -> None:
    """Print JSON for Graphviz; optionally install and verify it with pydot."""
    from skore_skills.env import ensure_graphviz

    text, code = ensure_graphviz(Path.cwd(), execute=execute)
    click.echo(text, nl=False)
    if code:
        raise SystemExit(code)


@env_group.command("verify")
@click.argument("packages", nargs=-1, required=False)
@click.option(
    "--execute",
    is_flag=True,
    help="Run the import check instead of printing JSON only.",
)
def env_verify(packages: tuple[str, ...], execute: bool) -> None:
    """Print (or run) an agent-env import check."""
    import json

    from skore_skills.env import verify_environment

    payload, code = verify_environment(
        Path.cwd(), list(packages) if packages else None, execute=execute
    )
    click.echo(json.dumps(payload, indent=2))
    if code:
        raise SystemExit(code)


@env_group.command("init")
@click.option(
    "--manager",
    required=True,
    type=click.Choice(
        ["pixi", "uv", "poetry", "hatch", "conda", "pip-venv"],
        case_sensitive=True,
    ),
)
@click.option(
    "--force",
    is_flag=True,
    help="Replace conda environment files if they already exist.",
)
def env_init(manager: str, force: bool) -> None:
    """Write manager and agent tables into pyproject.toml (or conda YAML)."""
    from skore_skills.env import init_environment

    text, code = init_environment(Path.cwd(), manager, force=force)
    click.echo(text, nl=False)
    if code:
        raise SystemExit(code)


@cli.group("policy")
def policy_group() -> None:
    """Read and write the ``workspace`` section of ``.skore``."""


@policy_group.command("set")
@click.argument("key")
@click.argument("value")
def policy_set(key: str, value: str) -> None:
    """Set one dotted workspace policy key and print the section JSON."""
    import json

    from skore_skills.policy import set_policy_value

    try:
        payload = set_policy_value(Path.cwd(), key, value)
    except ValueError as exc:
        raise click.ClickException(str(exc)) from exc
    click.echo(json.dumps(payload, indent=2))


@cli.group("git")
def git_group() -> None:
    """Merge ignore rules, classify review paths, and print the end-turn hook."""


@git_group.command("ignore-merge")
@click.option(
    "--keep",
    "keep_paths",
    multiple=True,
    help="Force-track a hidden path after the user decides to keep it.",
)
@click.option(
    "--decide",
    is_flag=True,
    help="Record this as the hidden-path answer: --keep tracked, the rest ignored.",
)
def git_ignore_merge_cmd(keep_paths: tuple[str, ...], decide: bool) -> None:
    """Union packaged ignore rules into ``.gitignore``. No git commands."""
    from skore_skills.git import run_ignore_merge

    _emit_git(lambda: run_ignore_merge(Path.cwd(), keep=keep_paths, decide=decide))


@git_group.command("end-turn")
@click.option(
    "--stage",
    required=True,
    type=click.Choice(LOOP_STAGES, case_sensitive=True),
    help="Loop stage that just finished.",
)
def git_end_turn_cmd(stage: str) -> None:
    """Print whether to load ``persist-ml-git``. Never commits."""
    from skore_skills.git import run_end_turn

    _emit_git(lambda: run_end_turn(Path.cwd(), stage))


@git_group.command("review")
def git_review_cmd() -> None:
    """Print dirty paths that need a keep-or-ignore decision."""
    from skore_skills.git import run_review

    _emit_git(lambda: run_review(Path.cwd()))


@git_group.command("snapshot")
def git_snapshot_cmd() -> None:
    """Print whether to commit the tree before setup writes. Never commits."""
    from skore_skills.git import run_snapshot

    _emit_git(lambda: run_snapshot(Path.cwd()))


@git_group.command("review-decide")
@click.option(
    "--keep",
    "keep_paths",
    multiple=True,
    help="Track a review path the user chose to keep.",
)
@click.option(
    "--ignore",
    "ignore_paths",
    multiple=True,
    help="Ignore a review path the user chose not to keep.",
)
def git_review_decide_cmd(
    keep_paths: tuple[str, ...], ignore_paths: tuple[str, ...]
) -> None:
    """Record review choices in ``.gitignore``. No git add or commit."""
    from skore_skills.git import run_review_decide

    _emit_git(
        lambda: run_review_decide(Path.cwd(), keep=keep_paths, ignore=ignore_paths)
    )


def main() -> None:
    """Run the CLI (``python -m skore_skills`` / console script)."""
    cli()
