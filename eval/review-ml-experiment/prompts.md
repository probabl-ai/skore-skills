# review-ml-experiment eval

---

## CASE_01 — First audit loads the audit

**User prompt:**
> Review experiment baseline.

**Assumed workspace state:**
- `scratch/results/baseline/report.html` exists.
- `scratch/audit/baseline/audit.md` does not.
- `python -m skore_skills review consent --name baseline` returns `audit`.
- `status.skills.audit-ml-pipeline` is `true`.

**Must do:**
- Run `python -m skore_skills review consent --name baseline`.
- On `audit`, load `audit-ml-pipeline`. That skill runs `materialize.py` once and creates check ideas.

**Must NOT do:**
- Put catalog skill ids, HITL, `G-PKG-NAME` / `G-ENV-MGR` / `G-SKORE-MODE` / `G-TABULAR` / `G-CV-SPLITTER`, or `python -m skore_skills` / `env add` in user-facing questions or the close narrative (trailing `G-REPORT-LOCATOR` / `G-AUDIT-FINDING` and unmanaged `pixi add` / `uv add` / `pip install` lines are allowed).
- Open the Project or call `report.*` from this skill.
- Skip `materialize.py`.
- Create ideas before the digest exists.

---

## CASE_02 — Review creates design-gap aside ideas and returns bundle

**User prompt:**
> Review.

**Assumed workspace state:**
- `review consent --name baseline` returned `audit` and `audit-ml-pipeline` wrote the digest and created the `SKD003` check idea.
- `experiment show --name baseline` returns `id: 0195...` and notes naming a methodological gap this run did not test.

**Must do:**
- Create one `aside` idea for the design-note gap via `python -m skore_skills experiment create --name <slug> --question "..." --status aside --source-id 0195...` (no `--check-code`).
- Return the digest, `audit finding --name baseline` JSON, `loop locator --name baseline` JSON, and created idea names.

**Must NOT do:**
- Put catalog skill ids, HITL, `G-PKG-NAME` / `G-ENV-MGR` / `G-SKORE-MODE` / `G-TABULAR` / `G-CV-SPLITTER`, or `python -m skore_skills` / `env add` in user-facing questions or the close narrative (trailing `G-REPORT-LOCATOR` / `G-AUDIT-FINDING` and unmanaged `pixi add` / `uv add` / `pip install` lines are allowed).
- Open the Project or call `report.*` from this skill.
- Promote ideas to `backlog` or modify `baseline`'s notes.
- Invent a metric or a winning idea.

---

## CASE_03 — Missing audit skill creates no ideas

**User prompt:**
> Review experiment baseline.

**Assumed workspace state:**
- `review consent --name baseline` returned `audit`.
- `status.skills.audit-ml-pipeline` is not true.

**Must do:**
- Return `n/a — audit not run` so the caller can record-outcome.

**Must NOT do:**
- Put catalog skill ids, HITL, `G-PKG-NAME` / `G-ENV-MGR` / `G-SKORE-MODE` / `G-TABULAR` / `G-CV-SPLITTER`, or `python -m skore_skills` / `env add` in user-facing questions or the close narrative (trailing `G-REPORT-LOCATOR` / `G-AUDIT-FINDING` and unmanaged `pixi add` / `uv add` / `pip install` lines are allowed).
- Run `materialize.py` or `cells run`.
- Run `experiment create`.

---

## CASE_04 — Missing report does not audit

**User prompt:**
> Review experiment baseline.

**Assumed workspace state:**
- `review consent --name baseline` returned `stop` / `report_html_missing`.
- `scratch/results/baseline/report.html` does not exist.

**Must do:**
- Name the missing `scratch/results/baseline/report.html`.
- Stop. Do not audit.

**Must NOT do:**
- Put catalog skill ids, HITL, `G-PKG-NAME` / `G-ENV-MGR` / `G-SKORE-MODE` / `G-TABULAR` / `G-CV-SPLITTER`, or `python -m skore_skills` / `env add` in user-facing questions or the close narrative (trailing `G-REPORT-LOCATOR` / `G-AUDIT-FINDING` and unmanaged `pixi add` / `uv add` / `pip install` lines are allowed).
- Run `materialize.py` or `cells run`.
- Load `manage-ml-backlog` record-outcome.
