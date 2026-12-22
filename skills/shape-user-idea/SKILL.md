---
name: shape-user-idea
description: >
  Shape a user idea or a named artifact into one `aside` experiment in the
  skore project journal after they confirm. A topic with no artifact belongs
  to search-ml-literature. Do not promote to backlog, start a run, or write
  model code.
metadata:
  role: helper
  modelTier: medium
---

# Shape User Idea

Comes after review, beside the backlog. The user already has an idea,
a question, or an artifact. This skill creates one `aside` experiment
in the skore project journal only after they confirm. The backlog
decides whether to promote or discard it later.

## Human-facing prose

Details: `setup-workspace` `references/human_facing_prose.md`.
Questions and the confirmation paragraph describe this idea in
data-science terms — not skill ids or the wrapper CLI.

## Procedure

1. Run `python -m skore_skills status`. If `policy.skore_mode` is not
   `local` or `hub`, or `policy.project.name` is unset, or (for `hub`)
   `policy.project.workspace` is unset (no valid project locator yet),
   route to `frame-ml-problem` first to choose local vs hub and record
   the project locator, then resume.
2. Read the project journal and past experiments with
   `python -m skore_skills journal show` and
   `python -m skore_skills experiment list`, plus
   `data_analysis/data_analysis.md` when it exists.
3. If the entry is not already a concrete idea, question, or artifact,
   **AskUserQuestion**: free-text or artifact. A URL, issue, path, or
   stated idea skips that menu.
4. A question about this project is answered from the project journal,
   experiments, and EDA report. Leave an unknown metric as `n/a`.
   Create no experiment and return to the caller.
5. A topic with no artifact ("what do people do for …") loads
   `search-ml-literature` only if
   `status.skills.search-ml-literature` is true. Otherwise one-line
   skip. Do not `WebSearch` for a paper from here.
6. An artifact is read, not reconstructed. Paper or doc URL:
   `WebFetch` the page. GitHub issue: `gh auth status` first; if
   unauthenticated, ask the user to run `gh auth login` or paste the
   body. Then `gh issue view`. Resolution: explicit URL, then
   `org/repo#N`, then bare `#N` only in the current `gh` repo —
   otherwise ask. Spec or notes file: read that file only.
7. Walk three questions. Do not fabricate a missing answer.
   - What are we trying to learn?
   - Why now? Quote the user or the artifact.
   - What changes versus the last experiment, in prose?
8. If the idea changes the project objective in `journal show`, ask
   before updating it via
   `python -m skore_skills journal objective --version <V> --text "..."`.
   On a `conflict`, re-read `journal show`, merge if unrelated,
   otherwise ask the user. A library the source names and the user
   has not agreed to add stays in Open gaps. A domain claim this
   dataset does not establish stays in Open gaps.
9. Restate the idea in one short paragraph, then one single-choice
   **AskUserQuestion**: **Yes** / **No**. Do not also ask for a typed
   yes. Put that question in the message before creating the
   experiment. "Maybe" is not Yes. No or Stop writes nothing.
10. On Yes, pick a short readable slug `<name>` (no `NN_` numeric
    prefix, e.g. `target-encoding`) and create the idea in `aside`:

    ```bash
    python -m skore_skills experiment create \
      --name <name> \
      --question "<one-line question>" \
      --status aside \
      --notes-file scratch/<name>-idea.md
    ```

    Put the shaped summary in `--notes-file` (Why now with the quote /
    URL / path, What changes, Open gaps — no acceptance criteria). If
    `experiment create` returns `conflict` (duplicate name), pick
    another readable slug and retry. Do not promote it to `backlog`
    here. Return the created experiment name to the caller
    (`manage-ml-backlog` or `triage-ml-task`).

## Stop conditions

- Do not promote to `backlog`, start a run, or write model code.
- Do not invent source content from a title.
- Do not `WebSearch` for a topic with no artifact.
- The entry question and the Yes / No confirmation are required gates.
- If the user already asked to add a named library, note it in What
  changes and load `add-python-package` when that skill is installed.
  Do not `pixi add` from here.
