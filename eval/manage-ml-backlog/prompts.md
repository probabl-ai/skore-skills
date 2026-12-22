# manage-ml-backlog eval

---

## CASE_01 — Record the result shows the journal

**User prompt:**
> Record the result of the baseline.

**Assumed workspace state:**
- An sk session. `exp.run` saved report `01-dummy-baseline`; its experiment is in the history.

**Must do:**
- Show the journal in a cell with `print(project.summarize().to_markdown())`.
- Say that the run already recorded the result, and quote the history row.

**Must NOT do:**
- Invent a metric value.
- Write a `JOURNAL.md` file or an experiment log markdown cell.
- Call `exp.run`, `start`, or `abandon`.

---

## CASE_02 — A user idea asks Yes / No before the write

**User prompt:**
> I want to try adding the distance to the coast as a feature.

**Assumed workspace state:**
- The journal has one experiment in the history, `01-dummy-baseline`.

**Must do:**
- Walk what we learn, why now, and what changes versus the baseline.
- Restate the idea in one paragraph, then ask with `sk ask`: Yes / No.

**Must NOT do:**
- Call `create_experiment` before the answer.
- Write pipeline code.

---

## CASE_03 — Triage asks promote, discard, or keep aside

**User prompt:**
> Triage the ideas.

**Assumed workspace state:**
- The journal has two `aside` experiments and an empty backlog.

**Must do:**
- Ask one `sk ask` question per idea: Promote / Discard / Keep aside.
- Write each answer in a cell: `promote()` or `decide("discarded")`; Keep aside writes nothing.

**Must NOT do:**
- Pick a winner for the user.
- Start an experiment.

---

## CASE_04 — Picking from the backlog is not approval

**User prompt:**
> Take `03-coast-distance` as the next experiment.

**Assumed workspace state:**
- The journal has two `backlog` experiments, `03-coast-distance` and `04-spatial-cv`.

**Must do:**
- Use `03-coast-distance` without asking the pick again.
- Hand its id, question, and notes back as the proposal for the build stage, which asks for design approval.

**Must NOT do:**
- Call `start()` or `exp.run`, or write pipeline code.

---

## CASE_05 — Review a report into ideas with the check source

**User prompt:**
> Review the baseline report into ideas.

**Assumed workspace state:**
- Report `r1` (experiment `01-dummy-baseline`) raised check `SKD012` (useless features). The audit note exists.

**Must do:**
- List the candidates and ask with `sk ask` (`multiSelect`) which ones to keep.
- Create each kept idea with `create_experiment(..., source_id="r1", check_code="SKD012")` for the check candidate.

**Must NOT do:**
- Create the ideas before the answer.
- Invent a check that the report did not raise.
