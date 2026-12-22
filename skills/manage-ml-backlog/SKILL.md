---
name: manage-ml-backlog
description: >
  Record experiment outcomes, turn reports and user ideas into idea notes, and
  triage them into a backlog. The experiment log is one markdown cell of the
  session with History, Ideas, and Backlog tables, edited in place.

  TRIGGER after an audit or an evaluation, when a run finishes, when the user
  asks to record a result, has an idea ("I want to try X", "what if we", a
  pasted URL or document), asks what to try next, or asks to triage the ideas.

  HOW TO USE: read the session cells and the reports, pick one mode (record,
  review, shape, triage, pick), ask with `sk ask`, then edit the log cell with
  `sk cell edit`. Never design, fit, or evaluate the next experiment here.
metadata:
  modelTier: medium
---

# Manage ML Backlog

Cadence between experiments. This skill keeps the experiment log and the idea notes of the session.
It does not own exploration, framing, build, smoke, evaluation, or audit methodology.

## Human-facing prose

The log, idea notes, and questions describe **this** project's experiments and ideas in
data-science words, not skill ids, `G-*` names, or the CLI. Name cells and reports by id in inline
code; the user reads them in the timeline.

## The experiment log

One markdown cell, found with `sk cell list --json` by its first line `## Experiment log`. Create it
with `sk cell add --markdown` the first time a mode needs to write; afterwards edit it in place with
`sk cell edit <id> <content>`. Never add a second log cell. Keep the three tables in this order and
with these columns:

```
## Experiment log

### History
| Experiment | Intent | Status | Headline result | Report |
|---|---|---|---|---|

### Ideas
| Idea | Status | Experiment | Source |
|---|---|---|---|

### Backlog
| # | Item | Source |
|---|---|---|
```

- **History** `Status` is `planned`, `done`, or `abandoned`. `Report` is the report id or key from
  `sk report list --json`, or `n/a`.
- **Ideas** `Idea` is the slug of an idea note cell, `Status` is `open`, `discarded`, or `aside`.
  A promoted idea has no Ideas row.
- **Backlog** rows have stable `B<N>` indices. Do not renumber on removal.

Edit only the rows a mode names. Do not rewrite the other rows from memory: read the cell first.

## Idea notes

One markdown cell per idea, added with `sk cell add --markdown`:

```
# Idea: <slug>
- Experiment: <last History experiment, or n/a>
- Source: user | audit:<report>:<check code> | design:<experiment> | literature: <url>
- Triage: open
- Question:
- Why now:
- What changes:
- Open gaps:
```

No acceptance criteria. Why now carries the quote, the report fact, or the URL. Open gaps hold
transfer risks, disagreements, and domain claims this dataset does not establish. A library the
user has not agreed to add stays in Open gaps. A triage change edits the note's `Triage` line in
place with `sk cell edit`; never delete an idea note.

## Modes

Pick the mode from the request. A pending `sk ask` of this skill continues in its mode.

### Record an outcome

Run after an evaluation or an audit, or when the user says a run finished.

1. Find the report: the id the caller passed, else `sk report list --json` filtered by the
   experiment key. No report → write nothing, say so in one line.
2. Headline result: one metric, the comparison metric of the modeling decisions, copied from
   `sk report get <id> --json` (or from the audit note). Do not invent a number. No value → leave
   the row `planned` and say why.
3. Upsert the History row: `done` only when the smoke cell for this source passed and a headline
   exists. Never mark `done` while smoke is red.
4. If the project has goals, add one sentence from `sk goal evaluate --json`: met or not.
5. Return to the caller. Do not open idea triage: the caller did not ask what to try next.

### Review a report into ideas

Run after an audit, or on "review this experiment".

1. Read the report (`sk report get <id> --json`), its checks (`sk show checks-summary --prop
   report=<id>` when the user needs to see them), the design note cell, and the audit note cell
   when one exists. No audit note and the user wants one → load `audit-ml-pipeline` if available,
   then continue here.
2. One candidate per check issue or tip, plus one per methodological gap the design note named and
   this run did not test. A check candidate applies the recommendation of the documentation URL on
   that check in What changes. Do not invent papers, metrics, or a winner.
3. Show the candidates in one short list, then `sk ask` with `multiSelect`: which ones to keep as
   ideas. No option starts selected. Each kept one gets an idea note and an `open` Ideas row.

### Shape a user idea

The user already has an idea, a question, or a document.

1. A question about this project is answered from the session cells and reports. Leave an unknown
   metric as `n/a`. Write no note.
2. A topic with no document ("what do people do for …") is a literature search: load
   `research-ml-practice` if available, in direction mode, then continue here with the direction
   it returns. Missing skill → one-line skip. Do not invent papers or URLs.
3. A document is read, not reconstructed. Read a file from its path. For a URL, fetch it with the
   harness's own tools when it has them; otherwise ask the user to paste the content. Do not infer
   content from a title or a URL.
4. Walk three questions and do not fabricate a missing answer: What are we trying to learn? Why
   now (quote the user or the source)? What changes versus the last experiment?
5. If the idea changes the recorded project goal, ask before writing.
6. Restate the idea in one short paragraph, then one single-choice `sk ask`: **Yes** / **No**.
   "Maybe" is not Yes. No writes nothing. On Yes, add the idea note and an `open` Ideas row.

### Triage the ideas

1. Read the idea notes and the log. An `open` note whose Question and Source already match a
   Backlog row is set to `promoted` without asking, and its Ideas row is removed.
2. For the other `open` notes, `sk ask` one question per note: **Promote** / **Discard** / **Set
   aside**. Promote removes the Ideas row, appends `B<N>` (Item from Question, Source copied), and
   sets `Triage: promoted`. Discard and Set aside set that status on the note and the Ideas row and
   add no Backlog row.
3. No `open` note → say in one line how many are promoted, discarded, and set aside, and offer to
   revisit one. No note at all → one-line skip; do not fabricate `B1`.

### Pick the next experiment

1. Empty Backlog → say so and offer to shape an idea or review the last report.
2. Otherwise show the Backlog rows in order and `sk ask` one pick, unless the user already named a
   `B<N>`. Say in 2–4 lines what the pick authorizes: a design to approve, no model code yet.
3. Remove that Backlog row and add a `planned` History row for it. Return the row's Item and
   Source as the proposal to `triage-ml-task`, which routes it to the build stage. Build owns the
   design and its approval.

## Stop conditions

- Do not design, fit, smoke, or evaluate an experiment in this skill.
- Do not invent metrics, report ids, papers, or URLs.
- Do not pick a winning idea; the human triages.
- Do not delete an idea note or renumber a Backlog row.
- Do not write a second experiment log cell; edit the one that exists.
- A pick from the Backlog is not design approval.

## End of turn

A caller that dispatched this skill keeps the close: return the log cell id and the idea note cell
ids. A direct turn closes with 2–4 sentences on what changed in the log, then loads
`triage-ml-task` if available.
