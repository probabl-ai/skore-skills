---
name: search-ml-literature
description: >
  Search scientific and technical sources and create one `aside` idea in the
  skore project journal for the direction the user confirms. Comes after
  review, beside the backlog. Do not call research-ml-practice. Do not promote
  to backlog, start a run, or pick a winner.
metadata:
  role: helper
  modelTier: medium
---

# Search ML Literature

Comes after review, beside the backlog. Source is a query, not an
artifact the user already named. Show a few directions, then create one
`aside` experiment in the skore project journal for the direction they
confirm. `manage-ml-backlog` decides whether to promote or discard it
later.

## Human-facing prose

Details: `setup-workspace` `references/human_facing_prose.md`.
Directions and the pick question are scientific options for this
project — not skill ids or the wrapper CLI.

## Procedure

1. Run `python -m skore_skills status`. If `policy.skore_mode` is not
   `local` or `hub`, or `policy.project.name` is unset, or (for `hub`)
   `policy.project.workspace` is unset (no valid project locator yet),
   route to `frame-ml-problem` first to configure local vs hub and
   record the locator, then resume. Read the project journal with
   `python -m skore_skills journal show`, past experiments with
   `python -m skore_skills experiment list`, and the EDA summary when
   `data_analysis/data_analysis.md` exists. If the query is too vague
   to search, ask once.
2. Rewrite the query as a problem class before any search. Drop
   dataset names, loader names (`sklearn.datasets`, `fetch_*`), and
   Kaggle slugs. Journal and EDA are context for that rewrite, not
   search strings.
3. Search scientific and technical sources. Fetch the primary pages.
   When sources disagree, say so. Do not fill a gap from memory after
   a search has run. If search cannot run, say so and stop. Do not
   invent papers, URLs, or claims.
4. Write `scratch/research/direction-<slug>.md` when that write can
   run. Do not paste it into chat.
5. Show two to four directions. Each one: a one-line idea, why it
   might transfer here, what it would change, and the URL plus the
   claim. Do not rank a winner.
6. **AskUserQuestion**: pick one, narrow the query, or stop. Narrow
   restarts at step 2. Stop creates no idea.
7. If this turn is not already an explicit yes, restate the picked
   direction in one short paragraph, then one single-choice
   **AskUserQuestion**: **Yes** / **No**. Do not also ask for a typed
   yes. Until Yes, that paragraph and the question are the whole
   message. "Maybe" is not Yes. No or Stop writes nothing.
8. On Yes, create one `aside` experiment in the skore project journal
   with a short readable slug `<name>` (no `NN_` prefix):

   ```bash
   python -m skore_skills experiment create \
     --name <name> \
     --question "<one-line question>" \
     --status aside \
     --notes-file scratch/research/direction-<name>.md
   ```

   Include the primary URL(s), transfer rationale, what changes, and
   Open gaps (transfer risks, disagreements, domain claims this
   dataset does not establish, and any library named only by a source)
   in `--notes-file`. If `experiment create` returns `conflict`
   (duplicate name), pick another readable slug and retry. Do not
   promote it to `backlog` here. Return the created experiment name to
   the caller.

## Stop conditions

- Do not load `research-ml-practice`.
- Do not promote to `backlog`, start a run, or write model code.
- Do not search a dataset proper name, a loader, or a Kaggle slug.
- Do not add a package or run `env add` / `pixi add`.
- Do not treat one blog as ground truth.
