---
name: review-ml-experiment
description: >
  Coordinate post-run experiment review: run `audit-ml-pipeline` when the
  digest is missing, then create `aside` design-gap ideas in the skore project
  journal for methodological gaps named in the experiment's notes that this
  run did not test. Trigger after a successful evaluate, on "review this
  experiment", or when review consent is audit or proceed.
metadata:
  role: helper
  modelTier: medium
---

# Review ML Experiment

Optional loop step after evaluate. Record-outcome stays with the
caller (`model-ml-pipeline` / `evaluate-ml-pipeline` via
`manage-ml-backlog`). `audit-ml-pipeline` creates `aside` ideas for
fired skore checks; this skill adds `aside` ideas for methodological
gaps named in the experiment's notes and returns the review bundle.

## Human-facing prose

Details: `setup-workspace` `references/human_facing_prose.md`.
Idea notes describe this report and follow-up — not skill ids,
`cells run`, or the wrapper CLI.

## Procedure

1. Run `python -m skore_skills status` and
   `python -m skore_skills review consent --name <name>`. Treat JSON
   `action` as authoritative.
   - `stop` — no `scratch/results/<name>/report.html`. Name that file
     and stop. Do not audit. Do not record-outcome.
   - `audit` — report exists, digest does not. Load
     `audit-ml-pipeline` when installed. That skill runs
     `materialize.py` once, derives G-AUDIT-FINDING, and creates one
     `aside` idea per fired issue or tip check (`--source-id <id>
     --check-code <code>`).
   - `proceed` — digest already on disk. Do not re-run
     `materialize.py` unless the user asked to re-audit (which loads
     `audit-ml-pipeline`).
2. Missing audit skill → one-line skip. Return `n/a — audit not run`
   and create no ideas. Do not open the Project or call `report.*`
   here.
3. Read the experiment via
   `python -m skore_skills experiment show --name <name>`, the EDA
   summary (`data_analysis/data_analysis.md` when present), and the
   audit digest (`scratch/audit/<name>/audit.md`).
   - Check candidates (`Issues:` / `Tips:`) are already raised by
     `audit-ml-pipeline` with `--check-code`.
   - Identify any methodological gap that the experiment's notes named
     (e.g. under Risks or Out of scope) and this run did not test.
   - A user idea or literature query does not belong here: after this
     skill returns, `shape-user-idea` or `search-ml-literature`
     handles those when requested. Load `research-ml-practice` only if
     `status.skills.research-ml-practice` is true and a candidate
     needs sources. Do not invent papers, metrics, or a winner.
4. For each design-gap candidate, create one `aside` idea linked to
   this experiment's id (no `--check-code`, so its source label is
   `design:<name>`):

   ```bash
   python -m skore_skills experiment create \
     --name <short-slug> \
     --question "<one-line question>" \
     --status aside \
     --source-id <experiment-id> \
     --notes-file scratch/audit/<name>/<short-slug>.md
   ```

   If `experiment create` returns `conflict` (duplicate name), pick
   another readable slug and retry. Do not promote ideas to `backlog`
   here.
5. Return the digest, JSON `finding` from
   `python -m skore_skills audit finding --name <name>`, JSON
   `locator` from `python -m skore_skills loop locator --name <name>`,
   and the created idea names (both check ideas and design-gap ideas)
   to the caller.

## Stop conditions

- On `proceed`, do not re-run `materialize.py` unless the user asked
  to re-audit.
- Do not promote ideas to `backlog`, modify `experiment.notes` on the
  reviewed run, or start another experiment.
- Do not call `skore.evaluate`, `experiment.run`, or `project.put`.
- Do not pick a winning idea.
- Do not invent a missing child's procedure.
