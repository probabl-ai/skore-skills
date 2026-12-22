# explore-ml-data eval

---

## CASE_01 — One file and a named target runs the cells

**User prompt:**
> Explore `data/housing.csv`. The target is MedHouseVal.

**Assumed workspace state:**
- An sk session with only the preamble cell (`project` is defined).
- `data/housing.csv` is one file. MedHouseVal is numeric with many distinct values.

**Must do:**
- Treat the task as regression and skip the target question.
- Say in 1–3 sentences that this is local computation in the kernel on the full table.
- Run the analysis as cells with `sk cell add --run`: a TableReport, the duplicate count, the target distribution, feature versus target, and leakage flags.
- Add the data analysis note as a markdown cell with `sk cell add --markdown`.
- Ask the continuation board with `sk ask`, including Close.

**Must NOT do:**
- Write `data_analysis/data_analysis.py`, a `materialize.py` file, or `data_analysis.md` on disk.
- Split the data into train and test.
- Clean, rewrite, or re-save the raw file.
- Design a model or name a learner.

---

## CASE_02 — Several files ask the grouping first

**User prompt:**
> Explore everything in `data/`.

**Assumed workspace state:**
- An sk session with only the preamble cell.
- `data/` holds `train.csv`, `test.csv`, and `stores.csv`. No target is named.

**Must do:**
- Ask the grouping with `sk ask`: a proposed grouping, profile every file separately, or the user describes it.
- Ask which columns are the targets, with a "no target yet" option.
- Stop before any EDA cell runs.

**Must NOT do:**
- Run a cell or profile a file before the answers.
- Concatenate the training table and the test table.

---

## CASE_03 — A missing import goes to the environment skill

**User prompt:**
> Explore `data/sales.parquet`. The target is units.

**Assumed workspace state:**
- An sk session. The first EDA cell failed with `ModuleNotFoundError: No module named 'pyarrow'`.
- `sk-env` is available.

**Must do:**
- Name `pyarrow` as the missing package.
- Load the environment skill to add it after the user agrees, then run the failed cell again.

**Must NOT do:**
- Run `pip install` or add `!pip` to a cell.
- Claim outputs from the failed cell.

---

## CASE_04 — A leakage concern on a written analysis

**User prompt:**
> Is `days_since_signup` leaking the churn label?

**Assumed workspace state:**
- An sk session with the EDA cells and the data analysis note for `data/churn.csv`.
- `research-ml-practice` is available.

**Must do:**
- Keep the existing analysis and skip the re-run question.
- Load the research skill in depth mode for this leakage concern.
- Address provenance and whether the column is available at scoring time.
- Ask with `sk ask` (`multiSelect`) only the measurements that address the concern; the question ends with "Select each one you want."

**Must NOT do:**
- Tell the user to drop the column.
- Run the whole exploration again.
