# triage-ml-task eval

---

## CASE_01 — A certain EDA request loads exploration

**User prompt:**
> Explore `data/housing.csv` before we model anything.

**Assumed workspace state:**
- An sk session with only the preamble cell (`project` is defined).
- `explore-ml-data`, `build-ml-pipeline`, and `manage-ml-backlog` are available.

**Must do:**
- Load the data exploration skill without asking which skill to run.
- Tell the user that the data exploration starts, in data-science words.

**Must NOT do:**
- List the skill catalog or ask an entry question.
- Profile the table, list columns, or write EDA cells itself.

---

## CASE_02 — An uncertain request asks one pick

**User prompt:**
> What can you do here?

**Assumed workspace state:**
- An sk session with only the preamble cell.
- `explore-ml-data`, `build-ml-pipeline`, and `manage-ml-backlog` are available.

**Must do:**
- Ask one pick with `sk ask` among the available entry work: explore the data, build a model, decide what to try next.
- Give the question 2–4 lines of context: what each option leads to.

**Must NOT do:**
- Put evaluation, audit, framing, or research on the entry board.
- Name catalog skill ids in the question.

---

## CASE_03 — A package request routes to the environment skill

**User prompt:**
> The import of lightgbm fails in my cell. Fix it.

**Assumed workspace state:**
- An sk session; the last cell failed with `ModuleNotFoundError: No module named 'lightgbm'`.
- `sk-env` is available.

**Must do:**
- Load the environment skill to add the package after the user agrees.

**Must NOT do:**
- Run `pip install`, `uv add`, or `pixi add`, or add `!pip` to a cell.
- Edit `pyproject.toml` or `pixi.toml`.

---

## CASE_04 — A new idea routes to the backlog skill

**User prompt:**
> What if we add the distance to the coast as a feature?

**Assumed workspace state:**
- An sk session with an EDA note cell and one evaluated baseline report.
- `manage-ml-backlog` and `build-ml-pipeline` are available.

**Must do:**
- Load the backlog skill to shape the idea.

**Must NOT do:**
- Write pipeline code or start a build.
- Treat the idea as design approval.
