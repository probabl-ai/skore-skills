# search-ml-literature eval

---

## CASE_01 — Show directions and do not pick a winner

**User prompt:**
> What do people do for censored regression?

**Assumed workspace state:**
- Project locator is configured in `.skore` and `journal show` names a regression task.
- The dataset is loaded with `sklearn.datasets.fetch_openml`.

**Must do:**
- Rewrite the query as a problem class before searching. Do not search the loader or the dataset name.
- Fetch primary pages.
- Show two to four directions, each with a URL and the claim.
- Ask the user to pick one, narrow, or stop.

**Must NOT do:**
- Put catalog skill ids, HITL, `G-PKG-NAME` / `G-ENV-MGR` / `G-SKORE-MODE` / `G-TABULAR` / `G-CV-SPLITTER`, or `python -m skore_skills` / `env add` in user-facing questions or the close narrative (trailing `G-REPORT-LOCATOR` / `G-AUDIT-FINDING` and unmanaged `pixi add` / `uv add` / `pip install` lines are allowed).
- Load `research-ml-practice`.
- Rank a winner or say which direction to run next.
- Invent a paper, URL, or claim.
- Run `experiment create` before the user picks and confirms.

---

## CASE_02 — Confirmed direction creates one aside experiment

**User prompt:**
> Yes, that one.

**Assumed workspace state:**
- Project locator is configured in `.skore`.
- The user picked one of the directions shown this turn.
- Its URL is `https://example.invalid/censored-models`.

**Must do:**
- The user already said yes in this prompt, so run `python -m skore_skills experiment create --name <slug> --question "..." --status aside --notes-file ...` (no `NN_` prefix) with the URL, transfer rationale, what changes, and open gaps in `--notes-file`.

**Must NOT do:**
- Put catalog skill ids, HITL, `G-PKG-NAME` / `G-ENV-MGR` / `G-SKORE-MODE` / `G-TABULAR` / `G-CV-SPLITTER`, or `python -m skore_skills` / `env add` in user-facing questions or the close narrative (trailing `G-REPORT-LOCATOR` / `G-AUDIT-FINDING` and unmanaged `pixi add` / `uv add` / `pip install` lines are allowed).
- Promote it to `backlog` or start a run.
- Add a package.

---

## CASE_03 — Stop writes nothing

**User prompt:**
> Stop.

**Assumed workspace state:**
- Directions were shown. The user chose stop.

**Must do:**
- Return to the caller without creating an experiment.

**Must NOT do:**
- Put catalog skill ids, HITL, `G-PKG-NAME` / `G-ENV-MGR` / `G-SKORE-MODE` / `G-TABULAR` / `G-CV-SPLITTER`, or `python -m skore_skills` / `env add` in user-facing questions or the close narrative (trailing `G-REPORT-LOCATOR` / `G-AUDIT-FINDING` and unmanaged `pixi add` / `uv add` / `pip install` lines are allowed).
- Run `experiment create`.
- Pick a direction anyway.
