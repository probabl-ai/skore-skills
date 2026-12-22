---
name: model-ml-pipeline
description: >
  Require complete problem framing, create the first baseline experiment and
  design notes in the skore project journal for approval, then coordinate
  later choices, build, smoke testing, evaluation, and review. On a first
  landing, create the locked baseline experiment with design notes and ask
  for approval. Later landings offer only the choices the workspace justifies
  (an EDA proposal, Backlog, discussion). A missing framing or project locator
  loads `frame-ml-problem` and stops. After design notes are approved,
  coordinate build (pytest smoke is a build sub-step), the user's Evaluate
  (Recommended) / Modify / Stop gate, evaluation (`experiment.run`), and
  review. Not for a single action already owned by evaluate, audit, or smoke
  debugging.
metadata:
  modelTier: big
---

# Model ML Pipeline

This meta skill owns selection and ordering, not child methodology.
Do not load `smoke-test-ml-pipeline` as a sibling of evaluate.

## Human-facing prose

Details: `setup-workspace` `references/human_facing_prose.md`.
Experiment notes and `#` comments describe **this** experiment —
not the skills framework, the CLI, or the command that produced an
output. Questions, replies, and the close narrative use the same
data-science language — not skill ids, `G-*` names, or the wrapper
CLI. Trailing locator tokens stay index strings.
`<!-- results-embed: … -->` is a site marker. Authoring hints stay
in this skill. `style` is ruff only.

## Experiment & design notes

Experiments live in the skore project journal, identified by a
readable slug `<name>` with **no numeric prefix** (e.g. `baseline`,
`target-encoding`, not `01_baseline`). A name is lowercase letters,
digits, `-` and `_` only; `experiment create` rejects anything else.
`python -m skore_skills experiment template --name <name> --question "<question>"`
renders the notes template. Do not recreate it from memory. Fill
Question, Motivation, Method, and Risks as science (what to learn,
why now, what changes, what could invalidate the result), and store
the notes via:

- New experiment in backlog:
  `python -m skore_skills experiment create --name <name> --question "<question>" --status backlog --notes-file scratch/<name>-notes.md`
- Existing backlog row picked from Backlog:
  `python -m skore_skills experiment notes --name <name> --version <V> --file scratch/<name>-notes.md`

`experiment notes` **replaces** the stored notes. An existing row
may already hold notes from the idea it came from (source URL, user
quote, check recommendation, open gaps). Read them first with
`experiment show --name <name>` and carry every such fact into the
new text, under the matching section, or verbatim under
`## Background` when none fits.

On `conflict`: `duplicate` name → pick another slug; `stale_version`
→ re-read `experiment show --name <name>` and show the updated notes
before continuing. Lifecycle: `backlog` → `running` → `history` |
`abandoned` (plus `aside` / `discarded` for ideas). Those four
content sections freeze after approval; only Status, Results,
generated notebook viewers, and the Method
`<!-- results-embed: pipeline -->` embed change afterwards.
Abandoned: use
`experiment abandon --name <name> --reason "<reason>" --version <V>` (notes
freeze after abandonment). There is no "Success criteria" section. Keep
`## Notebooks` with Evaluation then Audit.

## Entry routing — deterministic

1. Run `python -m skore_skills status`. If `status.setup.pending`
   is non-empty and `status.skills.setup-ml-project` is true,
   load `setup-ml-project` and stop. Do not start this skill.
   When it returns, continue. Do not load it again on this turn.
   If that skill is not installed, name the pending pieces in
   one line and stop. Do not invent `git init`, scaffold, or
   `env init`. If `status.setup.env` or `status.setup.workspace`
   is `declined`, stop in one line. A declined `git` or
   `editable` is not asked again and does not block modeling.
2. **Framing is mandatory.** Run `python -m skore_skills frame show`.
   If `status.modeling_decisions` is not `locked`, or `frame show`
   returns anything other than `proceed` (including
   `missing_project_locator` or `missing_keys`), load
   `frame-ml-problem` only if `status.skills.frame-ml-problem` is
   true and stop. Do not invent modelling decisions, offer model
   choices, create experiment notes, or declare a pipeline. Missing
   skill → stop in one line. This includes an approved-experiment
   resume: do not build until framing is complete. A `proceed` whose
   `translation` is null has no splitter translation: say so and
   stop. Do not write model code. Do not present a choice list:
   no dummy predictor, standard baseline, EDA-driven proposal,
   Backlog row, or discussion.
3. **Resume beats menu.** If the user names an experiment `<name>`,
   or `status.active_experiment` names an unfinished experiment (a
   `running` row, or a `backlog` row with design notes), run
   `python -m skore_skills design consent --name <name>`. Treat
   JSON `action` as authoritative. `proceed` → resume that experiment
   directly; do not ask how to start again. `ask` → Design
   approval below (render JSON `context` inline per § Gate
   context); do not write code. A request to drop that experiment,
   or to work on something else, wins over resume. `stop` → missing notes (none, or idea
   notes that are not yet a design; keep their content): create or
   populate the notes with `experiment template` + `experiment create`
   / `experiment notes` (or `aside`/`abandoned`/`discarded`: explain
   and do not implement). Do not infer approval from "build it".
   Missing notes: no `site build`, no fill from memory. A finished
   experiment (`history` or `abandoned`), including the one in
   `status.last_experiment` or `status.policy.loop.name`, is never
   resumed unless the user names it; with no active experiment, go to
   step 4.

   A `running` row is a claim, and the journal does not record whose
   (check `status` with `experiment show --name <name>`). Unless this
   session started it, or the user's message asks to resume it by
   name, do not resume it yet: **AskUserQuestion**, **Resume it** (it
   is mine) / **Leave it** (someone else may be working on it). On
   **Leave it**, do not write to that row; go to step 4 and skip that
   name in `pending_design` and `approved_unbuilt`. The same applies
   to a `running` row found in either list.
4. Otherwise run `python -m skore_skills model choices`. Treat its
   JSON as authoritative (`model_names`, `backlog`, `ideas`,
   `pending_design`, `approved_unbuilt`, `choices`).
   - `pending_design` non-empty — a design note was written but not
     approved yet (for example the locked baseline created last
     turn). Resume the first row: run
     `python -m skore_skills design consent --name <name>` and follow
     Design approval below. Do not create another experiment and do
     not present the menu.
   - `approved_unbuilt` non-empty — a design was approved but its
     `experiments/<name>.py` does not exist yet (an interrupted
     turn). Resume the first row: `design consent --name <name>`
     returns `proceed`; continue with the Approved-design implement
     loop. Do not create another experiment and do not present the
     menu.
   - `action` `stop` / `modeling_decisions_unlocked` — load
     `frame-ml-problem` and stop. Do not offer a model menu.
   - If `choices` includes `baseline` and the user did not ask to
     discuss, propose a pipeline from the EDA, or pick a backlog
     item, do not AskUserQuestion. Take the locked-baseline
     contract below. On this turn, run that contract in order —
     `python -m skore_skills status`, `python -m skore_skills
     model choices`, `python -m skore_skills experiment template
     --name <name>`, then `experiment create --status backlog` with
     the populated notes — before any design-note prose or question.
     The only gate after the note is the three lines in the
     locked-baseline contract, not Yes / No.
   - An explicit discuss, EDA, or backlog request takes that
     branch even when `baseline` is present. Do not show the menu
     first.
   - Otherwise present exactly `choices[]`, in returned order, in
     one single-choice **AskUserQuestion**. Drop `baseline` from
     that question: it is not a menu item.
     - `eda_proposal` → **Propose a pipeline from the EDA**
     - `backlog` → **Pick from the Backlog**
     - `discuss` → **Discuss the next step**

   Carry each choice's JSON `reason` as its description so the user
   reads why it is on offer. Choosing backlog asks which row, not
   whether to build it. When `backlog` is empty and `ideas` is
   non-empty, you may note that `manage-ml-backlog` can promote an
   `aside` idea.

Do not add a disabled choice, infer availability yourself, or
reorder the list. In particular: no locked-baseline choice when
`model_names` is non-empty; no EDA proposal unless
`data_analysis` is `present`; no Backlog option when `backlog` is
empty. Discussion is present only after framing is complete.

## Gate context

Every approval question carries its own context. Before asking,
state in 2–4 lines what the answer authorizes, the facts it rests
on — echoed inline — and what each option does, in data-science
terms (Approve / Modify / Stop; dummy vs baseline). On the
locked-baseline branch, those lines name the baseline and its
note only, and the options are the three lines in that contract.
Do not name skill ids or `G-*` tokens in the question. A file link
is an addition, never the context.

On `design consent` `ask`, the JSON `context` holds those facts:
`question`, `source`, `files_touched`, `change`, and up to two
`risks`. Quote them in the message (question and planned change
first, then the risks the user may push back on). After the notes
are populated, and before **Approve** / **Modify** / **Stop**, run
`python -m skore_skills site build --if-stale` when site policy
is true. In that same question, say the website has been
updated and paste the `file://` line from that output
verbatim. Do not name `html/experiments/<name>.html`. An empty
field means the notes do not state that fact: say the notes are
not ready for approval and offer to populate them; never fill them
from memory. Do not `site build` an empty shell.

## Choice contracts

An EDA proposal or a discussion first produces a user-confirmed
proposal and approved experiment notes. The proposal yes agrees
that idea. A locked baseline and a backlog row do not: the framing
decisions or the picked row is the decision. The notes are approved
only by Design approval below. No branch writes model code before
that gate is `proceed`. Pick a unique readable slug `<name>` (no
`NN_` prefix); never overwrite an existing experiment.

- **Locked baseline (`baseline`).** Name the experiment `baseline`:
  that name is reserved, and `model choices` stops offering this
  choice once a `backlog`, `running`, `history`, or `abandoned` row
  has it. The notes name the one
  comparison model the journal already recorded. A `dummy` token is a
  `DummyClassifier` or `DummyRegressor` inside the normal skrub
  DataOps declaration: it proves loading, fit/predict, and pytest
  smoke, and it is not expected to add predictive value. Any
  other token (`logistic`, `seasonal_naive`, `group_mean`,
  `production`) is that one comparison model. Do not upgrade it
  to another estimator. Do not AskUserQuestion before the notes.
  The message lists these commands, in order, before any
  design-note text. A workspace summary is not a substitute:

  ```
  python -m skore_skills status
  python -m skore_skills model choices
  python -m skore_skills experiment template --name <name>
  python -m skore_skills experiment create --name <name> --question "<question>" --status backlog --notes-file scratch/<name>-notes.md
  ```

  Then fill Question, Motivation, Method, and Risks from the
  locked baseline, its note, and the comparison metric. Before
  the question, two to four lines name that baseline and its
  note. They do not say what Approve allows. The question is
  only these three lines:

  - **Approve** — accept this note
  - **Modify** — change this note
  - **Stop** — leave this note unchanged

  Nothing follows those lines. Do not mention discuss, an EDA
  proposal, or the backlog unless the user already asked for one
  of those. Keep the normal post-smoke Evaluate (Recommended) /
  Modify / Stop gate for a later turn.
- **EDA proposal (`eda_proposal`).** Read
  `data_analysis/data_analysis.md` and the project objective. Cite
  the EDA findings that motivate one pipeline proposal. Do not invent
  findings or present multiple silent alternatives. Restate the
  proposal, then one single-choice **AskUserQuestion**: **Yes** /
  **No**. Do not also ask for a typed yes. "Maybe" is not Yes.
  No or Stop writes nothing. A later Yes (the tool answer, or an
  explicit yes on a later turn) is what authorizes the write.
  On Yes, create the experiment in `backlog` with populated notes,
  then Design approval, before build.
- **Backlog (`backlog`).** Load `manage-ml-backlog` only if
  `status.skills.manage-ml-backlog` is true. Else one-line skip;
  do not invent a Backlog. Pass the `backlog` rows returned by
  the CLI. That skill asks for one backlog experiment when the user
  has not named one, and asks only for shaping facts the row does
  not state. It does not ask Yes / No. When it returns the proposal
  (including the experiment's `name` and `version`), populate its
  notes from `experiment template` + that question, source, the
  row's existing notes, and the facts just given via `experiment notes --name <name> --version
  <V>` (the version returned after the row was claimed), then Design
  approval, before build. Do not add an estimator
  or a procedure neither the row (its notes included) nor those
  facts stated. Do not add
  a new Backlog idea in this branch.
- **Discussion (`discuss`).** Have an open conversation about what
  to learn, why now, and what changes. Restate the agreed idea,
  then one single-choice **AskUserQuestion**: **Yes** / **No**.
  Do not also ask for a typed yes. "Maybe" is not Yes. No or Stop
  writes nothing. A later Yes (the tool answer, or an explicit
  yes on a later turn) is what authorizes the write. Only after
  that confirmation create the experiment in `backlog` with
  populated notes, then Design approval. If no idea is agreed,
  return to the entry choices.

## Before execution

This dispatcher labels the next kind of work but does not
duplicate a child's detailed preview.

- For `discuss`, proposal shaping, or literature-backed design
  work, emit 1–3 natural sentences saying this is **LLM
  discussion/research** over recorded project facts, with no
  model fit, smoke test, or CV. Name any scratch research note or
  design note that may be written and stop at confirmation.
- For an approved implementation, say which child comes next and
  the broad sequence: local pipeline preparation → small
  real-data smoke fit/predict → optional full-dataset evaluation
  → review. Then let `build-ml-pipeline`,
  `smoke-test-ml-pipeline`, `evaluate-ml-pipeline`, and
  `review-ml-experiment` each own the single detailed Before
  execution preview at its actual compute boundary. The dispatcher
  preview is those four phase names only, one short line each. Do
  not mention the Method viewer, a site rebuild, a row-count
  assertion, or `skore.evaluate`. Do not list
  their commands (`status`, `frame show`, `design consent`,
  `smoke run`) or a DataOps declaration in this preview. Do not
  name `loop notebooks` or `notebook convert`. Notebooks stay
  off until a report exists. With no shell, that four-phase
  paragraph is the whole answer: do not name the post-smoke
  Evaluate / Modify / Stop question, an unfitted `site build`,
  or `pipeline.svg`.

Do not invent minute estimates at dispatcher level. Name a known
duration only when explicit measured evidence is available;
otherwise leave cost details to the child that knows data scope,
folds, and selected views. Pending proposal/design approval may
preview the sequence but never starts local work.

If the experiment notes are missing, this turn only names
`python -m skore_skills experiment template --name <name>` and
`experiment create` / `experiment notes` and stops, except on the
locked-baseline branch and on a backlog proposal that skill already
returned. Those two create/populate Question / Motivation / Method /
Risks in this same turn, then Design approval. Do not fill those
sections from memory when the command did not run this turn.

## Design approval

One gate approves populated notes. Run
`python -m skore_skills design consent --name <name>`.
`proceed` → already approved; do not ask again. `ask` → render
the JSON `context` inline (§ Gate context), including the site
preview when `policy.site`, then **AskUserQuestion** (single
choice), in order: **Approve** / **Modify** / **Stop**. Do not
also ask in chat whether the note looks right.
- **Approve** → run
  `python -m skore_skills design approve --name <name> --version <V>`.
  Do not type the date. On `conflict` (`stale_version`), re-read
  `experiment show`, show the updated notes, and confirm before
  approving. Re-run `design consent`; code starts only on `proceed`.
- **Modify** → update the notes via
  `experiment notes --name <name> --version <V>` and ask this gate
  again.
- **Stop** → do not implement. When the row is `running` and is
  yours (claimed this session, or the user chose to resume it),
  release it with
  `python -m skore_skills experiment release --name <name> --version <V>`
  so another user or agent can pick it up. Say in one line that the
  design stays in the backlog and can be dropped on request (load
  `manage-ml-backlog` to drop it). A stopped design must not block
  other work: when this gate came from a resume, go on to Workflow
  step 4 in the same turn and skip that name in `pending_design` and
  `approved_unbuilt`.

## Approved-design implement loop

1. Load `build-ml-pipeline` only if `status.skills.build-ml-pipeline`
   is true; else one-line skip and stop — do not declare the
   pipeline from this meta. That skill loads `smoke-test-ml-pipeline`
   after the experiment file exists and runs
   `python -m skore_skills smoke run --name <name>`. JSON `stop`
   stays in build (modify the pipeline, re-run `smoke run`).
   Do not tell the user to edit the smoke test's expected row
   count so it matches the sample.
   `proceed`: build reports the design, then
   `python -m skore_skills evaluate consent --name <name>`
   (Evaluate / Modify / Stop on `ask`, with that JSON `context`
   rendered inline per § Gate context). Build also writes the
   unfitted Method viewer
   (`scratch/results/<name>/pipeline.svg` and the DataOp report
   `scratch/results/<name>/pipeline/`) and, when
   `policy.site` is true and `export-ml-site` is installed, runs
   `site build --if-stale` after that snapshot and before Evaluate so Method
   shows that report. Missing or skipped EDA does not defer it.
   The post-loop rebuild refreshes the same unevaluated report;
   it does not replace this one. Do not fill
   `experiments/<name>.py` at this unfitted snapshot if it
   already contains `experiment.run` or `skore.evaluate`. That ban
   ends when `loop notebooks` returns `convert`.
2. Only if the user chose **Evaluate** and `smoke run` is `proceed`: load
   `evaluate-ml-pipeline` only if `status.skills.evaluate-ml-pipeline`
   is true. It reuses the DataOp `cv`, writes `experiment.run` in the
   experiment script, executes `materialize.py` once (moving the
   experiment to `history`). Re-run `status` first, then
   `python -m skore_skills evaluate consent --name <name>`. Consent
   JSON is authoritative, not the user's wording alone. Missing
   `evaluate-ml-pipeline` → one-line skip. Do not invent that skill's
   steps.
3. After a successful dispatched evaluate (locator returned): run
   `python -m skore_skills review consent --name <name>`. Treat
   JSON `action` as authoritative.
   - `stop` — no `scratch/results/<name>/report.html`. Do not
     review. Name that file. This is the evaluation snapshot, not
     the site launcher `report.html`. Do not record-outcome.
   - `audit` or `proceed` — load `review-ml-experiment` only if
     `status.skills.review-ml-experiment` is true. It returns the
     digest, G-AUDIT-FINDING, locator, and created idea names. Do
     not load `audit-ml-pipeline` from this dispatcher.
     Then § Close, in that order.
   - Missing skill → one-line skip and run § Close with
     `n/a — audit not run`.

Do not duplicate child-skill methodology. Before new library
symbols are written, children use
`python -m skore_skills api get <dotted>...`. Several symbols
go in one call.

## Stop conditions

- Pending setup (`status.setup.pending` non-empty): load
  `setup-ml-project` and do not start build. A declined `git`
  is not asked again. A declined env or workspace stops.
- Generic model landing: do not hand-author the menu; run
  `python -m skore_skills model choices`.
- If experiment notes are missing, this turn only names
  `experiment template` + `experiment create` / `experiment notes`
  and stops, except the locked baseline and a returned backlog
  proposal. Those create/populate Question / Motivation / Method /
  Risks in the same turn, then Design approval. Do not fill the
  template from memory when the command did not run. Do not
  `site build` before notes exist.
- Require `design consent --name <name>` `proceed` before code. Do
  not treat "the user asked to build", or a chat yes on drafted
  notes, as approval.
- Do not open an approval gate whose only context is a file path;
  render the `context` facts inline (§ Gate context).
- Preserve identical `<name>` across project experiment,
  `experiments/<name>.py`, `tests/smoke/test_<name>.py`, and
  `audit/<name>.py` (no `NN_` prefix).
- Do not replace skrub DataOps with bare sklearn Pipeline.
- Do not persist a result as complete while `smoke run` is `stop`.
- Do not load evaluate (or write `experiment.run`) before the
  post-smoke HITL answer is Evaluate (`evaluate consent` `ask`),
  or while `smoke run` is `stop`.
- Do not load `smoke-test-ml-pipeline` from this dispatcher.
- Do not duplicate child-skill methodology in this dispatcher.
- If `status.data_analysis` is `missing`, continue with facts the user
  stated; do not invent an exploratory data analysis report.
- Literature-backed feature-engineering or learner-family
  questions: load `build-ml-pipeline` only if
  `status.skills.build-ml-pipeline` is true (it loads
  `research-ml-practice` only if `status.skills.research-ml-practice`
  is true). Else one-line skip. Do not distill research
  here; do not invent papers from memory.

## Close

Reached only after review returns, a missing review skill, or
red smoke. The four-phase preview does not enter here, and
neither does `review consent` `stop`. Run the steps in
this order. Do not reorder them. `loop notebooks` continues only
on `skip`. `record` is the `loop artifacts` action, not this
gate. Red smoke skips steps 3 and 4: do not mark the
experiment complete. This dispatcher owns the user-facing close.
Children return locator / digest / finding and do not preview it.

1. `python -m skore_skills loop notebooks --name <name>`. Treat
   JSON `action` as authoritative. Do not record-outcome,
   `site build`, or `git end-turn` while `action` is `convert`.
2. On `convert`, run
   `python -m skore_skills notebook fill <source>` for every
   `experiments/` or `audit/` entry, with `--html` when `html`
   is true. Do not `notebook convert` those files. Fill does not
   `put`. Re-run the matching `materialize.py` first only when
   that human call changed since the run that wrote the current
   artifacts. Filling only `audit/<name>.py` does not finish the
   close. Re-run step 1 until `action` is `skip`. Missing
   jupytext / nbformat / nbconvert → one-line skip naming
   `add-python-package`; do not fail the turn. `skip` /
   `not_evaluated` means the report is missing: do not fill an
   unfitted script. When `action` is `convert`, the
   unfitted-snapshot ban does not apply, including when
   `experiments/<name>.py` already contains `experiment.run`.
3. record-outcome, only once step 1 is `skip`. Load
   `manage-ml-backlog` only if
   `status.skills.manage-ml-backlog` is true, in **record-outcome
   mode**, handing it `<name>`, the locator evaluate already
   returned, plus the optional headline and G-AUDIT-FINDING
   (`n/a — audit not run` when skipped). Else one-line skip; do
   not update `experiment.notes` from this meta. It updates
   `## Status` and `## Results` in `experiment.notes`, then returns.
   It does not open idea triage. Never mark complete while
   `smoke run` is `stop`. Missing headline becomes `n/a`, never an
   invented metric.
4. `site build` only when `policy.site` is true and
   `export-ml-site` is installed:
   `python -m skore_skills site build --if-stale`, so the Method DataOp
   report and Results replace the construct-time snapshot. Skip
   in one line otherwise. Site build embeds
   `audit/<name>.nb.html` under `## Notebooks`; do not add
   `<!-- results-embed: audit -->`. If `site build` errors with
   `mkdocs-material is required`, load `add-python-package` for
   `mkdocs-material` (agent) and build once more. Do not
   `pixi add` / `uv add`. Name a build error; do not fail the
   turn.
5. User-facing close. 2–6 sentences of the result, grounded in
   the audit digest when present (Checks + Metrics), else the
   user's headline / `report.txt`. Do not invent a metric. When
   check or design ideas were created, propose upkeep (discard,
   promote, or run a backlog item). When `policy.site` is true and
   the build ran, say the website has been updated and paste the
   `file://` line from that output verbatim. Do not name
   `html/experiments/<name>.html`. When the site was not built, do
   not claim it was updated. Then G-REPORT-LOCATOR (the locator
   evaluate passed up, or `n/a — backend did not expose a locator`)
   first among tokens, then G-AUDIT-FINDING. Index strings, not the
   narrative.
6. `python -m skore_skills git end-turn --stage implement`. If
   JSON `action` is `invoke`, load `persist-ml-git` only if
   `status.skills.persist-ml-git` is true and stop; that skill
   returns to triage. If persist is missing, name the pending
   `staged` paths and stop. Otherwise load `triage-ml-task` only
   if `status.skills.triage-ml-task` is true; else stop. Do not
   run `git commit` in this skill.
