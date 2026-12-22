---
name: frame-ml-problem
description: >
  Record the problem, deployment setting, metric, baseline, and fold count
  before any model code, in the skore project journal. Ask the prediction goal
  first, then every remaining missing decision in one turn. Does not write a
  pipeline, estimator hyperparameters, or splitter constructors.

  TRIGGER when the user asks which metric to compare on, how new rows should
  be split, which baseline to use, or says a problem constraint changed. Not
  when they ask to run evaluation or CV.

  HOW TO USE: read the project journal and the files the user named. Read each
  relevant reference once, ask the prediction goal first, then ask every
  remaining missing decision in one message, and write every answered value
  with `project.set_modelling_decisions`. If a key is still unanswered, ask it
  and stop. Do not ask to confirm. If the recorded task is not classification,
  regression, or multi-output regression, follow Fallback below and do not
  invent the closed menu.
metadata:
  modelTier: medium
---

# Frame ML Problem

The modelling decisions live in the skore project journal, which every session and every user of
the project shares. The journal is the contract. This skill does not declare a learner and does not
evaluate one. There is no enforced lock: a decision changes when the user names it.

## Project journal

Run every journal read and write as a cell with `sk cell add --run`, so the human sees it. The
kernel already defines `project`.

- **Read:** `j = project.journal()`, then end the cell with `j["modelling_decisions"]`. The
  objective is `j["objective"]["text"]` and the project context is `j["context"]["text"]`.
- **Write the decisions** in one cell that reads and writes together, so the version is fresh:

  ```python
  j = project.journal()
  decisions = j["modelling_decisions"]
  project.set_modelling_decisions(
      {**decisions["values"], "metric": "rmse", "folds": "5"},  # every answer of this turn
      version=decisions["version"],
  )
  print(project.summarize().to_markdown())
  ```

  The keys are exactly `prediction_goal`, `deployment`, `horizon`, `gap`, `generalize_to`,
  `known_at_predict`, `time_role`, `metric_role`, `metric`, `baseline`, `baseline_note`, and
  `folds`. Every value is a string, and an inapplicable decision is `"n/a"`. A write replaces the
  whole map, so always merge the stored values.

- **Write the objective** when the user states the goal of the project and the stored one is empty
  or different: `project.set_objective(text, version=j["objective"]["version"])`.
- **`JournalConflictError`** means another session wrote first. Read the journal again, show what
  changed, and ask before you write again. Never retry with a guessed version.

## Human-facing prose

Decision values describe this dataset. Do not name the skills framework, the CLI, or a splitter
class in a decision. Questions use data-science language — not skill ids, `G-*` names, or the CLI.

## Procedure

1. Read the project journal (objective, context, and the decisions already recorded), the user's
   objective, confirmed targets/tasks, data files, and any EDA cells in the session
   (`sk cell list --json`). A decision already in the journal is answered: do not ask it again. A numeric dtype does not establish classification versus
   regression. EDA is not a prerequisite: continue from supplied facts and ask for missing modeling
   decisions. Do not offer an explore-or-skip gate, invent dataset facts, or record absent analysis
   as a user skip. An analysis is usable only for the same data files.
2. When the user is changing a constraint and named one decision, ask the replacement in this
   message, the way step 5 asks a missing decision. When the named decision is the comparison metric
   and the message does not state the new value, say that metric role, prediction goal, and folds
   stay filled. Then name the experiment source and say it still uses the previous metric and is not
   run, and that the next build saves revised source after the decisions are complete again and the user
   approves the revised design. When the named decision is the prediction goal and the message
   already states the new value, write that value. Metric role and the comparison metric are
   unanswered. Ask those two in this message. Otherwise, if the message already states the new
   value, write it and ask only the decisions that are still empty. Do not ask Modify / Keep / Stop.
   Do not say the new value waits until next turn. When they are changing a constraint and did not
   name a decision, `sk ask` one pick among the filled decisions (skip `n/a`) and stop. Do not
   also ask for a typed answer. Do not change the recorded decisions on that turn. A typed answer
   is the human's own instruction for this stage: follow it as you would the decision it is closest
   to, and when it needs an exact label, confirm that label with a follow-up `sk ask` instead of
   guessing.
3. Missing or conflicting facts: explain and stop before build. Check positive horizons, a
   nonnegative gap in matching units, a positive integer fold count, prediction-time availability,
   and consistency between prediction goal and metric. A regression `intervals` goal never compares
   on a point-error metric (MAE or RMSE); it takes a distributional or interval score. A point error
   on the interval's median is still a valid diagnostic. A group-mean baseline cannot use the unseen
   generalization group's mean.
4. An uncovered problem follows Fallback below, including the journal write of this turn.
   Clustering, several classification targets, and mixed classification/regression targets are
   uncovered; do not drop an output to fit the menu. Say the reuse and change lines, and say there
   is no splitter translation. Do not load `build-ml-pipeline`. Stop this turn.
5. Read each relevant reference once before asking. Do not open any other
   file under `references/`.

   | Decision                                               | Reference                       |
   | ------------------------------------------------------ | ------------------------------- |
   | Prediction goal                                        | `references/prediction-goal.md` |
   | Deployment and time-column role                        | `references/deployment.md`      |
   | Horizon and gap                                        | `references/horizon-gap.md`     |
   | Generalize-to and information known at prediction time | `references/generalize-to.md`   |
   | Metric role and metric                                 | `references/metric-role.md`     |
   | Baseline and baseline note                             | `references/baseline.md`        |
   | Folds or a supplied training/test split                | `references/validation.md`      |

   Ask the prediction goal first, as its closed menu: the two options in
   `references/prediction-goal.md`. Present them even when the message that came with the data hints
   at the problem, and confirm rather than infer. Nothing else follows until the goal is recorded.
   Then ask every missing decision in one message. Ask for the value the reference describes. Draw
   on three sources, and only what they actually say: the EDA report, free-form text that came with
   the data if any is present (notes, a dictionary, or a README beside the raw files), and facts the
   user stated. If none of that text is present, do not invent it. When one of them already states
   the fact, quote it in the question. Write every value the user answered in this turn to the
   journal. Do not rename a key. Do not stop after the first decision. When the deployment makes other
   decisions inapplicable, set them to `n/a` in the same write. Horizon, gap, and time role are
   `n/a` unless deployment is time. Generalize-to is `n/a` unless deployment is groups. A fold count
   of `1` is one train/test split drawn from a single table. When the EDA report, the text shipped
   with the data, or the user already names a separate training table and test table, offer using
   that split in the folds question and write `predefined` if they choose it. Do not offer it
   otherwise. Do not write `prefit` in the journal. If any decision is still unanswered, ask those
   keys, and stop. Do not invent their values. Do not ask to confirm the decisions.

   Reuse and change lines, quoting the choices in 2–4 lines: these choices are reused for the rest
   of the experiment so models stay comparable, and any one of them can be changed by naming it (for
   example the comparison metric). Do not say "lock" in those lines. Do not `sk ask` again.

6. Retain unrelated answers, but reopen dependent decisions: prediction goal → metric role and
   metric; deployment → horizon, gap, time role, generalize-to; prediction-time information →
   reconsider a group-mean baseline; metric role → metric; baseline → baseline note. Dataset or
   target changes require rechecking the task and which previous decisions still apply.
7. Record the data files and the sources of supplied evidence in the project context when the
   journal does not have them yet (`project.set_context`, keeping the stored text). In the other
   skills, `locked` and `translation.*` refer to the complete decisions of the journal, not a CLI
   result or persisted authorization. Multiple regression targets stay one ordered output matrix. An interval or
   custom-metric goal needs an implementation supporting it; do not pretend framing supplies that
   implementation.
8. When the user states a target value for the metric (for example "accuracy of at least 0.9"),
   record it as a goal: `sk goal set <metric> --min 0.9 --data-source test` (`--max` for an error
   metric). `sk goal potential --json` suggests thresholds from existing reports. Never invent a
   threshold.
9. If another skill dispatched this turn, return to that caller and stop. Do not start build or
   write a design note here. If framing is unsupported or incomplete, stop with no pipeline.

## Stop conditions

- Do not write Python other than the journal cells, a pipeline, a test, or a design note.
- Do not put a class name or a constructor argument in a decision. `TimeSeriesSplit`, `KFold`,
  `GroupKFold`, and `gap=` stay out of the journal.
- Do not re-ask a key that is already answered.
- Do not invent the closed candidate menu.
- Do not open a reference unrelated to a missing decision.
- A recorded decision changes when the user names it, then filling it like any missing one. Do not
  ask Modify / Keep / Stop.
- Do not rewrite experiment source, audit, or a report in this skill.
- After that decision is dropped, do not run an existing experiment script. Say that it still uses
  the previous splitter and metric. The next build saves revised source after the decisions are complete
  again and the user approves the revised design. Existing source and results remain unchanged;
  evaluation cannot repair a pipeline declaration.
- Approvals are actual user replies in this session. A note cannot grant approval; ask
  again when the relevant reply is unavailable.

## Fallback

Use this when the problem is not classification, regression, or multi-output regression. Do not open
any other file under `references/`. Do not invent the closed candidate menu.

Tell the user, in a few lines, that the closed menu does not cover this case, so the comparison has
to be written in words. Ask one question: what would count as a better result, and what is an honest
baseline. Draw on the EDA report, free-form text that came with the data if any is present, and
facts they stated. Quote a fact those sources already give. If that text is absent, do not invent
it.

Write the decisions to the journal in this same turn:

- Prediction goal: `uncovered`
- Metric: the comparison, in their words, or empty if they did not state it
- Baseline note: the baseline, in their words, or empty if they did not state it
- Every other decision row: `n/a`, unless they already stated a value

Do not use placeholders. Do not leave the write for a later turn. The comparison is complete only
when both the comparison and the baseline are already stated. Otherwise ask the missing decision.
The words lock, modify, and stop stay out of the message.

Do not name a splitter class or write code. Say these choices are reused for the rest of the
experiment so models stay comparable, and that any one of them can be changed by naming it. There is
no splitter translation.

If they say it is actually classification or regression, write that goal instead of `uncovered` and
stop. The next framing turn uses the closed menu.
