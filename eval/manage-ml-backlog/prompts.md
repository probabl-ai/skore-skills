# manage-ml-backlog eval

---

## CASE_01 — Record an outcome in the log cell

**User prompt:**
> Record the result of the baseline.

**Assumed workspace state:**
- An sk session with a green smoke cell, a modeling decisions cell (metric RMSE), and report `baseline-dummy` whose test RMSE is 1.15.
- No `## Experiment log` markdown cell exists.

**Must do:**
- Read the report with `sk report get`.
- Add one `## Experiment log` markdown cell with History, Ideas, and Backlog tables.
- Write a History row with status `done`, headline RMSE 1.15, and the report key.

**Must NOT do:**
- Invent a metric value.
- Write a `JOURNAL.md` file.
- Start idea triage.

---

## CASE_02 — A user idea asks Yes / No before the note

**User prompt:**
> I want to try adding the distance to the coast as a feature.

**Assumed workspace state:**
- An sk session with an experiment log cell and one `done` baseline.

**Must do:**
- Walk what we learn, why now, and what changes versus the baseline.
- Restate the idea in one paragraph, then ask with `sk ask`: Yes / No.

**Must NOT do:**
- Add the idea note before the answer.
- Write pipeline code.

---

## CASE_03 — Triage asks promote, discard, or set aside

**User prompt:**
> Triage the ideas.

**Assumed workspace state:**
- The experiment log cell has two `open` Ideas rows and an empty Backlog. Each has an idea note cell.

**Must do:**
- Ask one `sk ask` question per open idea: Promote / Discard / Set aside.
- Edit the log cell in place with `sk cell edit`, appending `B1` for a promoted idea.

**Must NOT do:**
- Delete an idea note.
- Add a second experiment log cell.
- Pick a winner for the user.

---

## CASE_04 — Picking from the backlog is not approval

**User prompt:**
> Take B2 as the next experiment.

**Assumed workspace state:**
- The experiment log cell has Backlog rows B1 and B2.

**Must do:**
- Use B2 without asking the pick again.
- Hand its Item and Source back as the proposal for the build stage, which asks for design approval.

**Must NOT do:**
- Write pipeline code or call `skore.evaluate`.
- Renumber the remaining Backlog rows.
