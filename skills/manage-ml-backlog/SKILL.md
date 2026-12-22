---
name: manage-ml-backlog
description: >
  Show the skore project journal, turn reports and user ideas into experiments
  that wait aside, and triage them into the backlog. The journal holds the
  history, the backlog, and the ideas, so every session shares them.

  TRIGGER after an audit, when the user asks to see the journal or what was
  tried, has an idea ("I want to try X", "what if we", a pasted URL or
  document), asks what to try next, or asks to triage the ideas.

  HOW TO USE: read the journal in a cell, pick one mode (show, review, shape,
  triage, pick), ask with `sk ask`, then write with `create_experiment`,
  `promote`, or `decide` in a cell. Never design, fit, or evaluate the next
  experiment here.
metadata:
  modelTier: medium
---

# Manage ML Backlog

Cadence between experiments. The skore project journal keeps every experiment of the project with a
status: `aside` (an idea), `discarded`, `backlog`, `running`, `history` (a run with its report), or
`abandoned`. This skill writes ideas and triages them. It does not own exploration, framing, build,
smoke, evaluation, or audit methodology. Build starts an experiment and evaluation runs it, so the
history records itself.

## Human-facing prose

Questions and replies describe **this** project's experiments and ideas in data-science words, not
skill ids, `G-*` names, statuses as code, or the CLI. Name experiments by their name and cells by id
in inline code.

## The journal

Run every read and write as a cell with `sk cell add --run`, so the human sees it. The kernel
already defines `project`.

- **Show:** `print(project.summarize().to_markdown())` renders the Goal, the Project context, the
  Modelling decisions, the History (with a headline from each report), the Backlog, the Ideas, and
  the Reports. The headline is rmse for regression and roc_auc for classification. When the
  comparison metric of the decisions is another one, read it from `sk report get <id> --json`.
- **List:** `project.experiments.frame()`: one row per experiment with `id`, `name`, `status`,
  `question`, `notes`, `source_id`, and `check_code`. Get one handle with
  `project.experiments.get("<id>")`.
- **Create an idea:**

  ```python
  from skore.agent import create_experiment

  idea = create_experiment(
      project, "03-coast-distance", "Does the distance to the coast lower the error?",
      notes=note_text,  # Why now, What changes, Open gaps, and the source
      source_id=None,   # a report id for an idea a report raised
      check_code=None,  # the check code for an idea a check raised
  )
  idea
  ```

  It starts `aside`. The `name` is the report key its run will use: a short unique slug
  `NN-what-changes`, with `NN` the next number after the experiments of the frame. A duplicate name
  is rejected: pick the next number. skore labels the source: `audit:<report>:checks.<code>` with a
  check code, `design:<report>` with only a source id, and `user` otherwise. A URL has no label of
  its own: put it in the notes.

- **Triage:** `exp.promote(notes=...)` moves an idea to the backlog, `exp.decide("discarded")`
  discards it, and `exp.decide("aside")` brings a discarded idea back. Keeping an idea aside writes
  nothing.
- Every write returns a new handle: keep it (`exp = exp.promote()`). `JournalConflictError` means
  another session wrote first: get the experiment again, show what changed, and ask before a retry.

The idea note in `notes` is plain text:

```
Why now: <the quote, the report fact, or the URL>
What changes: <versus the last experiment, in prose>
Open gaps: <transfer risks, disagreements, claims this dataset does not establish>
```

No acceptance criteria. A library the user has not agreed to add stays in Open gaps.

## Modes

Pick the mode from the request. A pending `sk ask` of this skill continues in its mode.

### Show the journal

On "what did we try", "record the result", or "where are we": run the show cell, then 2–4 sentences
on the history, the backlog, and the open ideas. A run already wrote its result. A report saved
outside the journal (no experiment with its id) is not in the history: say so in one line. An
experiment left `running` after a failed run is listed in the backlog section as running: name it.
If the project has goals, add one sentence from `sk goal evaluate --json`.

### Review a report into ideas

Run after an audit, or on "review this experiment".

1. Read the report (`sk report get <id> --json`), its checks (`sk show checks-summary --prop
   report=<id>` when the user needs to see them), its experiment (`project.experiments.get(<id>)`:
   the question and the design in its notes), and the audit note cell when one exists. No audit
   note and the user wants one → load `audit-ml-pipeline` if available, then continue here.
2. One candidate per check issue or tip (`source_id` = the report id, `check_code` = the code), and
   one per methodological gap the design named and this run did not test (`source_id` = the report
   id). A check candidate applies the recommendation of the documentation URL on that check in What
   changes. Do not invent papers, metrics, or a winner. skore rejects a second idea for the same
   report and check: skip that candidate and say it is already in the journal.
3. Show the candidates in one short list, then `sk ask` with `multiSelect`: which ones to keep as
   ideas. No option starts selected. Create one idea per kept candidate.

### Shape a user idea

The user already has an idea, a question, or a document.

1. A question about this project is answered from the journal, the session cells, and the reports.
   Leave an unknown metric as `n/a`. Write nothing.
2. A topic with no document ("what do people do for …") is a literature search: load
   `research-ml-practice` if available, in direction mode, then shape the direction the user keeps.
   Missing skill → one-line skip. Do not invent papers or URLs.
3. A document is read, not reconstructed. Read a file from its path. For a URL, fetch it with the
   harness's own tools when it has them; otherwise ask the user to paste the content. Do not infer
   content from a title or a URL.
4. Walk three questions and do not fabricate a missing answer: What are we trying to learn? Why now
   (quote the user or the source)? What changes versus the last experiment?
5. If the idea changes the objective of the journal, ask before writing.
6. Restate the idea in one short paragraph, then one single-choice `sk ask`: **Yes** / **No**.
   "Maybe" is not Yes. No writes nothing. On Yes, create the idea.

### Triage the ideas

1. List the `aside` experiments. None → say in one line how many are in the backlog and how many are
   discarded, and offer to bring a discarded one back. No experiment at all → one-line skip.
2. Ask one `sk ask` question per idea: **Promote** / **Discard** / **Keep aside**. Promote calls
   `promote()`, Discard calls `decide("discarded")`, and Keep aside writes nothing.
3. End with the show cell.

### Pick the next experiment

1. List the `backlog` experiments, oldest first. None → say so and offer to shape an idea or review
   the last report.
2. One row, or a request that already names one, is the pick. Otherwise `sk ask` one pick, with each
   question and source as context. Say in 2–4 lines what the pick authorizes: a design to approve,
   no model code yet.
3. Return the experiment id, its question, and its notes as the proposal to `triage-ml-task`, which
   routes it to the build stage. Build owns the design, its approval, and the start of the
   experiment.

## Stop conditions

- Do not design, fit, smoke, or evaluate an experiment in this skill. Do not call `start`, `run`,
  `release`, or `abandon`: build and evaluation own them.
- Do not invent metrics, report ids, papers, or URLs.
- Do not pick a winning idea; the human triages.
- Do not write the journal objective, context, or decisions: framing and exploration own them.
- A pick from the backlog is not design approval.

## End of turn

A caller that dispatched this skill keeps the close: return the names and ids of the experiments you
wrote. A direct turn closes with 2–4 sentences on what changed in the journal, then loads
`triage-ml-task` if available.
