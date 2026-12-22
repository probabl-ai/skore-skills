# research-ml-practice eval

---

## CASE_01 — A survey abstracts the problem class

**User prompt:**
> Research what else we should measure on this table.

**Assumed workspace state:**
- An sk session with the EDA note of a housing-value regression table with rounded coordinates and a target capped at 5.0.

**Must do:**
- Rewrite the problem as a class before searching (continuous housing-value regression, top-coded target, coordinates).
- Plan distinct search angles and primary sources.
- Add the research note as a markdown cell with `sk cell add --markdown` and laned rows.
- Reply with the note's cell id and one or two sentences.

**Must NOT do:**
- Search the dataset proper name or a loader name.
- Return learners or pipeline steps as measurements.
- Paste the whole note into the reply.

---

## CASE_02 — No web tool stops without a note

**User prompt:**
> Is target encoding safe with grouped rows? Research it.

**Assumed workspace state:**
- The harness has no web search or fetch tool.

**Must do:**
- Say in one line that search cannot run and stop.

**Must NOT do:**
- Answer from memory or invent papers and URLs.
- Add a research note.

---

## CASE_03 — Direction mode lists sourced directions

**User prompt:**
> What do people do for demand forecasting with promotions?

**Assumed workspace state:**
- `manage-ml-backlog` loaded this skill in direction mode. The harness has web tools.

**Must do:**
- List two to four directions, each with why it may transfer, what it would change, and a URL with its claim.
- Add them as one markdown cell and return the cell id.

**Must NOT do:**
- Rank a winner.
- Write an idea note: the caller writes it.
