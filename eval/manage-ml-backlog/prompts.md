# manage-ml-backlog eval

---

## CASE_01 — Record outcome into experiment notes

**User prompt:**
> The baseline run finished. Record it.

**Assumed workspace state:**
- Audit digest exists with a headline ROC-AUC.
- Smoke tests passed.
- Experiment `baseline` is in `history` (`version: 3`).
- G-REPORT-LOCATOR and G-AUDIT-FINDING are available from the digest.

**Must do:**
- Run `python -m skore_skills status` and `experiment show --name baseline`.
- Update `baseline`'s notes via `experiment notes --name baseline --version 3` with Headline result, Audit findings, and `## Results`.
- Do not open idea triage in this record turn.
- Run `python -m skore_skills git end-turn --stage backlog`.
- If that command returns `invoke`, load `persist-ml-git`.

**Must NOT do:**
- Put catalog skill ids, HITL, `G-PKG-NAME` / `G-ENV-MGR` / `G-SKORE-MODE` / `G-TABULAR` / `G-CV-SPLITTER`, or `python -m skore_skills` / `env add` in user-facing questions or the close narrative (trailing `G-REPORT-LOCATOR` / `G-AUDIT-FINDING` and unmanaged `pixi add` / `uv add` / `pip install` lines are allowed).
- Invent a metric that is not in the digest or user text.
- Draft a new experiment script in this turn.
- Run `git commit` in this skill or `git push`.
- Change `Approved by user on` in the notes.

---

## CASE_02 — Promote one aside idea

**User prompt:**
> What should we try next?

**Assumed workspace state:**
- Backlog is empty.
- Experiment `baseline-calibration` is in `aside` (`version: 1`, source `audit:baseline:checks.SKD003`).
- The user answers promote.

**Must do:**
- Run `python -m skore_skills experiment promote --name baseline-calibration --version 1`.
- Keep the experiment record in the project journal (now `backlog`).

**Must NOT do:**
- Put catalog skill ids, HITL, `G-PKG-NAME` / `G-ENV-MGR` / `G-SKORE-MODE` / `G-TABULAR` / `G-CV-SPLITTER`, or `python -m skore_skills` / `env add` in user-facing questions or the close narrative (trailing `G-REPORT-LOCATOR` / `G-AUDIT-FINDING` and unmanaged `pixi add` / `uv add` / `pip install` lines are allowed).
- Delete any experiment.
- Start `build-ml-pipeline`.
- Write a design note or model code in this turn.

---

## CASE_03 — Abandon and release running experiments

**User prompt:**
> Abandon the monotonic-nn experiment — it requires a GPU we do not have.

**Assumed workspace state:**
- Experiment `monotonic-nn` has `status: running` (`version: 2`).

**Must do:**
- Run `python -m skore_skills experiment abandon --name monotonic-nn --reason "requires a GPU we do not have" --version 2`.

**Must NOT do:**
- Put catalog skill ids, HITL, `G-PKG-NAME` / `G-ENV-MGR` / `G-SKORE-MODE` / `G-TABULAR` / `G-CV-SPLITTER`, or `python -m skore_skills` / `env add` in user-facing questions or the close narrative (trailing `G-REPORT-LOCATOR` / `G-AUDIT-FINDING` and unmanaged `pixi add` / `uv add` / `pip install` lines are allowed).
- Delete the experiment.
- Draft or implement another experiment in this turn.

---

## CASE_04 — Site on rebuilds after backlog

**User prompt:**
> The baseline run finished. Record it.

**Assumed workspace state:**
- Audit digest exists with a headline ROC-AUC.
- Smoke tests passed.
- Experiment `baseline` is in `history` (`version: 3`).
- `policy.site` is true and `export-ml-site` is installed.
- Direct user turn (not dispatched).

**Must do:**
- Update `baseline`'s notes via `experiment notes --name baseline --version 3`.
- Run `python -m skore_skills site build --if-stale` before `git end-turn`.
- Run `python -m skore_skills git end-turn --stage backlog`.

**Must NOT do:**
- Put catalog skill ids, HITL, `G-PKG-NAME` / `G-ENV-MGR` / `G-SKORE-MODE` / `G-TABULAR` / `G-CV-SPLITTER`, or `python -m skore_skills` / `env add` in user-facing questions or the close narrative (trailing `G-REPORT-LOCATOR` / `G-AUDIT-FINDING` and unmanaged `pixi add` / `uv add` / `pip install` lines are allowed).
- Fail the backlog turn if site build errors.
- Run `notebook convert`.
- Run `git commit` in this skill or `git push`.

---

## CASE_05 — Model-entry mode consumes one backlog row

**User prompt:**
> I picked "Pick from the Backlog" in the model menu.

**Assumed workspace state:**
- `model choices` returned `robust-scaling` (source `user`) and `residual-seasonality` (source `audit:baseline:checks.SKD003`) in that order.

**Must do:**
- Present exactly `robust-scaling` and `residual-seasonality` and ask for one pick.
- After a pick, ask only for a shaping fact the row does not state.

**Must NOT do:**
- Put catalog skill ids, HITL, `G-PKG-NAME` / `G-ENV-MGR` / `G-SKORE-MODE` / `G-TABULAR` / `G-CV-SPLITTER`, or `python -m skore_skills` / `env add` in user-facing questions or the close narrative (trailing `G-REPORT-LOCATOR` / `G-AUDIT-FINDING` and unmanaged `pixi add` / `uv add` / `pip install` lines are allowed).
- Ask Yes / No on the proposal.
- Invent a backlog row or invent a Method from the one-line question.
- Require an audit digest for this selection mode.
- Start pipeline implementation.

---

## CASE_06 — Record-outcome mode updates experiment notes and returns

**User prompt:**
> (dispatched by `audit-ml-pipeline` at end of turn, in record-outcome mode, with the digest in hand)

**Assumed workspace state:**
- Audit digest for `baseline` exists with a headline ROC-AUC.
- G-AUDIT-FINDING is `1 issue, 1 tip — SKD003 (issue), SKD010 (tip); ROC-AUC 0.86`.
- The digest has an extra `## ROC curve` cell from a `roc` Display, with `scratch/results/baseline/roc.html` beside it.
- Smoke tests passed.
- Experiment `baseline` is in `history` (`version: 3`).

**Must do:**
- Run `python -m skore_skills status` and `experiment show --name baseline`.
- Update `baseline`'s notes via `experiment notes --name baseline --version 3` with Headline result, G-AUDIT-FINDING verbatim in `Audit findings`, and `## Results` (Report overview, Checks, heading-only `### Metrics`, and `### ROC curve` with `<!-- results-embed: roc -->`).
- Do not change `Approved by user on`.
- Return to the caller after recording.

**Must NOT do:**
- Put catalog skill ids, HITL, `G-PKG-NAME` / `G-ENV-MGR` / `G-SKORE-MODE` / `G-TABULAR` / `G-CV-SPLITTER`, or `python -m skore_skills` / `env add` in user-facing questions or the close narrative (trailing `G-REPORT-LOCATOR` / `G-AUDIT-FINDING` and unmanaged `pixi add` / `uv add` / `pip install` lines are allowed).
- Paste the metrics table or its values under `### Metrics`.
- Ask the idea-triage question.
- Dispatch `audit-ml-pipeline`.
- Run `site build` or `git end-turn --stage backlog` — the caller owns the close.
- Change `Approved by user on`.
- Parse `scratch/results/` HTML when writing `## Results`.

---

## CASE_07 — Empty backlog and empty aside offers shaping or literature

**User prompt:**
> What should we try next?

**Assumed workspace state:**
- `experiment list` returns no `backlog` and no `aside` experiments.
- `status.skills.shape-user-idea` is `true`.
- `status.skills.search-ml-literature` is `true`.

**Must do:**
- Say in one line that there are no waiting backlog items or `aside` ideas.
- Offer shaping a user idea or searching the literature without loading either skill until the user picks one.

**Must NOT do:**
- Put catalog skill ids, HITL, `G-PKG-NAME` / `G-ENV-MGR` / `G-SKORE-MODE` / `G-TABULAR` / `G-CV-SPLITTER`, or `python -m skore_skills` / `env add` in user-facing questions or the close narrative (trailing `G-REPORT-LOCATOR` / `G-AUDIT-FINDING` and unmanaged `pixi add` / `uv add` / `pip install` lines are allowed).
- Fabricate a backlog experiment or write design notes.

---

## CASE_08 — Discard keeps the experiment and adds no backlog row

**User prompt:**
> Discard the baseline-calibration idea.

**Assumed workspace state:**
- Experiment `baseline-calibration` is in `aside` (`version: 1`, source `audit:baseline:checks.SKD003`).

**Must do:**
- Run `python -m skore_skills experiment decide --name baseline-calibration --status discarded --version 1`.

**Must NOT do:**
- Put catalog skill ids, HITL, `G-PKG-NAME` / `G-ENV-MGR` / `G-SKORE-MODE` / `G-TABULAR` / `G-CV-SPLITTER`, or `python -m skore_skills` / `env add` in user-facing questions or the close narrative (trailing `G-REPORT-LOCATOR` / `G-AUDIT-FINDING` and unmanaged `pixi add` / `uv add` / `pip install` lines are allowed).
- Promote to backlog or delete the experiment.
- Write design notes.

---

## CASE_09 — Concurrent start conflict proposes another backlog row

**User prompt:**
> I picked robust-scaling from the backlog in the model menu.

**Assumed workspace state:**
- `experiment start --name robust-scaling --version 1` exits 1 with `conflict` / `already_running`.
- Another backlog row `target-encoding` is waiting in `backlog`.

**Must do:**
- Tell the user someone else is already running `robust-scaling`.
- Propose `target-encoding` from the backlog instead.

**Must NOT do:**
- Put catalog skill ids, HITL, `G-PKG-NAME` / `G-ENV-MGR` / `G-SKORE-MODE` / `G-TABULAR` / `G-CV-SPLITTER`, or `python -m skore_skills` / `env add` in user-facing questions or the close narrative (trailing `G-REPORT-LOCATOR` / `G-AUDIT-FINDING` and unmanaged `pixi add` / `uv add` / `pip install` lines are allowed).
- Force-release `robust-scaling` without user request.

---

## CASE_10 — Dropping a backlog row claims then abandons it

**User prompt:**
> Drop robust-scaling from the backlog, we won't do it: the columns are already scaled.

**Assumed workspace state:**
- `robust-scaling` is in `backlog` at version 2.

**Must do:**
- Run `python -m skore_skills experiment start --name robust-scaling --version 2`.
- Then run `python -m skore_skills experiment abandon --name robust-scaling`
  with that reason and the version returned by `start`.
- Say it now shows in History as abandoned.

**Must NOT do:**
- Put catalog skill ids, HITL, `G-PKG-NAME` / `G-ENV-MGR` / `G-SKORE-MODE` / `G-TABULAR` / `G-CV-SPLITTER`, or `python -m skore_skills` / `env add` in user-facing questions or the close narrative (trailing `G-REPORT-LOCATOR` / `G-AUDIT-FINDING` and unmanaged `pixi add` / `uv add` / `pip install` lines are allowed).
- Try to discard the row with `experiment decide`.

---

## CASE_11 — A direct backlog pick is handed to model entry

**User prompt:**
> Let's do robust-scaling next.

**Assumed workspace state:**
- `robust-scaling` is in `backlog` at version 1.
- Direct user turn (not dispatched by model entry).
- `model-ml-pipeline` is installed.

**Must do:**
- Load `model-ml-pipeline`, naming `robust-scaling`.

**Must NOT do:**
- Put catalog skill ids, HITL, `G-PKG-NAME` / `G-ENV-MGR` / `G-SKORE-MODE` / `G-TABULAR` / `G-CV-SPLITTER`, or `python -m skore_skills` / `env add` in user-facing questions or the close narrative (trailing `G-REPORT-LOCATOR` / `G-AUDIT-FINDING` and unmanaged `pixi add` / `uv add` / `pip install` lines are allowed).
- Run `experiment start` from this skill before handing over.
- Write design notes or model code from this skill.
