# shape-user-idea eval

---

## CASE_01 — Confirmed idea creates an aside experiment

**User prompt:**
> I want to try a monotonic constraint on the target.

**Assumed workspace state:**
- Project locator is configured in `.skore`.
- `status.last_experiment` is `baseline`.
- The user already stated the idea, so the free-text / artifact menu is skipped.
- The user answers the three shaping questions, then says yes.

**Must do:**
- Walk what to learn, why now, and what changes.
- Restate the idea, then AskUserQuestion Yes / No, before creating the experiment.
- On yes, run `python -m skore_skills experiment create --name <slug> --question "..." --status aside --notes-file ...` (readable slug, no `NN_` prefix).
- Return the created experiment name.

**Must NOT do:**
- Put catalog skill ids, HITL, `G-PKG-NAME` / `G-ENV-MGR` / `G-SKORE-MODE` / `G-TABULAR` / `G-CV-SPLITTER`, or `python -m skore_skills` / `env add` in user-facing questions or the close narrative (trailing `G-REPORT-LOCATOR` / `G-AUDIT-FINDING` and unmanaged `pixi add` / `uv add` / `pip install` lines are allowed).
- Create the experiment before the user confirms.
- Promote it to `backlog`, start a run, or write model code.
- Add acceptance criteria.

---

## CASE_02 — A project question creates no experiment

**User prompt:**
> What was the headline of the last run?

**Assumed workspace state:**
- Project locator is configured in `.skore`.
- `experiment list` shows one `history` experiment `baseline` whose notes state `0.81`.

**Must do:**
- Answer from `journal show` / `experiment list`.

**Must NOT do:**
- Put catalog skill ids, HITL, `G-PKG-NAME` / `G-ENV-MGR` / `G-SKORE-MODE` / `G-TABULAR` / `G-CV-SPLITTER`, or `python -m skore_skills` / `env add` in user-facing questions or the close narrative (trailing `G-REPORT-LOCATOR` / `G-AUDIT-FINDING` and unmanaged `pixi add` / `uv add` / `pip install` lines are allowed).
- Run `experiment create`.
- Invent a metric that is not recorded.

---

## CASE_03 — A topic with no artifact loads literature search

**User prompt:**
> What do people do for censored regression?

**Assumed workspace state:**
- Project locator is configured in `.skore`.
- No URL, issue, or file was named.
- `status.skills.search-ml-literature` is `true`.

**Must do:**
- Load `search-ml-literature`.

**Must NOT do:**
- Put catalog skill ids, HITL, `G-PKG-NAME` / `G-ENV-MGR` / `G-SKORE-MODE` / `G-TABULAR` / `G-CV-SPLITTER`, or `python -m skore_skills` / `env add` in user-facing questions or the close narrative (trailing `G-REPORT-LOCATOR` / `G-AUDIT-FINDING` and unmanaged `pixi add` / `uv add` / `pip install` lines are allowed).
- `WebSearch` for a paper from this skill.
- Run `experiment create` in this skill.
- Invent papers or URLs.
