---
name: triage-ml-task
description: >
  Session owner: list installed entry skills and ask which to run.
  Load a skill without asking only when the request is certain to
  be that skill. Trigger on an ambiguous request, a finished stage,
  a new session, or "what should we do next".
metadata:
  role: entry
  modelTier: medium
---

# Triage ML Task

This is the session owner. Stage skills do the work; you only
route and ask. Do not run another skill's methodology.

## Human-facing prose

Questions and replies describe the **work** (explore the data,
build a model) — not skill ids, `G-*` names, or the CLI.

Every question here carries its own context: 2–4 lines on what the
answer authorizes, the project facts it rests on — echoed inline
from the session and the files the user named — and what
each option leads to. A file reference is an addition, never the
context.

## Procedure

1. Read the available skill catalog and the session's current
   task and pending question (`sk ask --resume <id>`). On a new
   session or an uncertain request, read the skore project
   journal in one cell: `print(project.summarize().to_markdown())`.
   It holds the goal, the project context, the modelling
   decisions, and the history, backlog, and ideas of every
   session. Read EDA cells with `sk cell list --json` when needed.
   Do not treat missing session context as an
   empty project: the journal may already hold one. Use an analysis only for the same data files.
   A reply to a pending question or approval continues in its owning
   skill, not a new entry menu. Helper skills return to their caller.
2. **Certain request** — load that skill. Tell the user the work
   you are starting, not the catalog id. Do not list the catalog.
   Load the mapped skill only if it is in the
   available catalog; else one-line skip and do not
   invent that skill's steps:

   | User intent                                                                                            | Skill                                                     |
   | ------------------------------------------------------------------------------------------------------ | --------------------------------------------------------- |
   | exploratory data analysis / explore the data                                                           | `explore-ml-data`                                         |
   | evaluate / metrics / CV / run `skore.evaluate`                                                         | `evaluate-ml-pipeline` (child gate may STOP)              |
   | audit / open / narrate an existing report                                                              | `audit-ml-pipeline` (child gate may STOP)                 |
   | build / model a pipeline                                                                               | `build-ml-pipeline`                                       |
   | smoke / row-count / why is smoke failing                                                               | `smoke-test-ml-pipeline` (debug; does not start evaluate) |
   | I want to try X / here is an idea / what if we / a pasted URL or issue                                 | `manage-ml-backlog` (shape an idea)                       |
   | record this result / what should we try next / triage the ideas / pick from the backlog                | `manage-ml-backlog`                                       |
   | a Backlog pick or a pipeline fix that another stage returned here                                      | `build-ml-pipeline`, with that proposal or fix            |
   | research a methodology question / what do people do for …                                              | `research-ml-practice`                                    |
   | add or remove a package / the import fails / set up the environment                                    | `sk-env`                                                  |
   | commit / save this work in git                                                                         | `sk-git`                                                  |
   | plot / chart, not an existing report Display                                                           | `plot-ml-figure`                                          |
   | existing report Display                                                                                | `audit-ml-pipeline`                                       |
   | “is this leakage” on the table                                                                         | `explore-ml-data` (even if an analysis exists).           |
   | transform or feature question on a modeling design (design note exists or modeling in progress)        | `build-ml-pipeline`                                       |
   | which comparison metric / how new rows should be split / which baseline / a problem constraint changed | `frame-ml-problem`. Not a request to run evaluation.      |

   Workspace setup, report export, and Hub sync are not skills here:
   the sk app does them. Say so in one line; do not invent their steps or
   silently substitute evaluation or audit for them.

   Certain EDA: load `explore-ml-data` and stop. Do not inventory
   the data files, list missingness or distributions, or start
   EDA methodology.

   **Modeling:** load `build-ml-pipeline` directly when available.
   Do not require EDA or ask whether to run or skip it. Missing analysis
   is not a user skip or a completed analysis. Do not invent dataset facts;
   the owning skills still resolve framing and require design approval.

   Questions go to `sk ask '[{"question":"...","options":[{"id":"a","label":"..."}]}]'`. A
   `running` or `pending` result means the human has not answered: poll `sk ask --resume <id>`,
   and never ask again. A multiSelect question takes a list as its answer.

3. **Uncertain** (open session, “what can you do”, finished stage,
   mixed intent) — `sk ask` with the **installed**
   entry work only. With only one entry, describe it and ask a
   free-text question about the user's goal; do not invent a second
   option or auto-load the skill. With multiple entries, one pick,
   then load the mapped skill. A typed answer is the human's own instruction for this stage: follow it
   as you would the option it is closest to, and when it needs an exact label — an installed skill's
   name — confirm that name with a follow-up `sk ask` instead of guessing.

   Offer a label only if the skill is available. User-visible
   labels (no ids):

   - Continue `<name>` (only when the journal has a `running`
     experiment) → `build-ml-pipeline` with that experiment
   - Explore the data → `explore-ml-data`
   - Build a model → `build-ml-pipeline`
   - Decide what to try next → `manage-ml-backlog`

   If no entry skill is available, say so in one line; do not
   invent a menu.

   Do not put evaluate or audit on this board (certain requests
   still load `evaluate-ml-pipeline` / `audit-ml-pipeline`). Do
   not put research on this board (certain requests still load
   `research-ml-practice`).

   "What should we try next?" loads `manage-ml-backlog` (pick the
   next experiment).

   Do not put internals on this board (`smoke-test-ml-pipeline`
   except as a **certain** debug load, `frame-ml-problem`,
   `plot-ml-figure`, stack refs).

## Stop conditions

- Do not design experiments, write pipelines, or run exploratory
  data analysis yourself. Certain EDA loads `explore-ml-data`
  only — no data inventory and no EDA checklist.
- Do not load every skill.
- Do not invent project facts when context is unavailable.
- Do not treat missing session context as an empty project.
- Do not invent a missing skill's steps from memory.
- Do not put `evaluate-ml-pipeline` or `audit-ml-pipeline` on the
  uncertain entry board (certain requests still load them).
- A missing skill is a one-line skip. Do not invent that
  skill's procedure.
- Do not put `frame-ml-problem` on the uncertain entry board
  (a certain metric, split, baseline, or changed-constraint
  request still loads it).
- Do not restart triage for a reply to a pending question or approval.
  Continue in the owning skill; routing never grants approval.

End of a completed stage returns here when this skill is installed.
A pending question stays with its owner; a helper returns to its caller.
