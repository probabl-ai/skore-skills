---
name: research-ml-practice
description: >
  Literature and web research for an ML methodology concern or a new idea, recorded
  as one research note (a markdown cell). Survey extra measurements for an
  exploration, deepen one named concern (leakage, transform, validation,
  learner family), or list literature directions for a query.

  TRIGGER when explore-ml-data, build-ml-pipeline, or manage-ml-backlog load
  this skill, or the user asks to research a methodology question or "what do
  people do for …". Not for routine profiling or a single API signature: use
  `sk kernel inspect`.

  HOW TO USE: pick a mode (survey, depth, direction). Abstract the problem
  class before searching (never the dataset proper name). Search distinct
  angles with the harness web tools, fetch primary sources, follow up if thin,
  add the note with `sk cell add --markdown`, and return its cell id plus one
  or two sentences. Never change data, pick the final learner, or write the
  design note.
metadata:
  role: helper
  modelTier: medium
---

# Research ML Practice

Worker skill. Callers own the stage turn and the user-facing summary. The research note is a
markdown cell: the session keeps it next to the analysis it informs.

## Human-facing prose

The note and the reply describe the problem class and the sources, not the skills framework or the
CLI. The reply is the note's cell id plus one or two sentences of the finding.

## Sequence

1. **Mode** (`references/search.md`):
   - The caller or the user names a concern (leakage, a transform, a split, a learner family) →
     **depth**. Do not run the survey first.
   - The caller asks which extra measurements are worth doing on an explored table → **survey**.
   - A query for new ideas with no document ("what do people do for …"), usually from
     `manage-ml-backlog` → **direction**.
   - Neither → if the session has an EDA note, run the survey; else `sk ask` for a named concern.
     Say that the answer only drives a literature search, no code. Do not start a depth search with
     an empty concern.
2. **Context.** Read the session notes and the EDA note (`sk cell list --json`). They are context
   for the rewrite, not search strings and not the answer list.
3. **Abstract the problem class** before any query (`references/search.md`).
4. **Search** with the harness's own web search and fetch tools. Two to four distinct angles,
   then fetch three to five primary pages. Follow up on any claim that has one source. If the
   harness has no web tool, or every search fails, say so in one line and stop: write no note and
   do not answer from memory.
5. **Note.** Add the note with `sk cell add --markdown`, using the template of the mode in
   `references/search.md`. Every factual claim carries its source URL. Survey and depth rows carry
   a lane (`measure`, `declare`, `evaluate`, `confirm`).
6. **Return** the cell id and one or two sentences to the caller. Do not paste the note into the
   reply: the user reads it in the timeline. The caller asks which extras to add, or which
   direction to keep.

## Stop conditions

- Do not drop, impute, or remove outliers. Do not change the split.
- Do not pick the final learner or architecture.
- Do not treat a single blog as ground truth; say when sources disagree. A numeric threshold needs
  two independent sources.
- Do not search the dataset proper name, a loader (`sklearn.datasets`, `fetch_*`), a Kaggle slug,
  or "baseline pipeline". Do not return learners or `Pipeline` steps as EDA extras.
- Do not copy the open questions of the EDA note onto the extras list without a source.
- Never answer from memory when search ran. Do not ask the user to go look something up.
- Do not add packages. Code that needs a library names it in the note.
- Do not write the EDA note, the design note, or the journal (no `create_experiment`): callers own
  those.
