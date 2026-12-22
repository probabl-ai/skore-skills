# plot-ml-figure eval

---

## CASE_01 — A distribution plot uses seaborn in a cell

**User prompt:**
> Plot the distribution of `price` per `city`.

**Assumed workspace state:**
- An sk session; the kernel holds a pandas DataFrame `FRAME` with `price` and `city`.

**Must do:**
- Use one seaborn figure-level call (for example `sns.displot` with `col=` or `hue=`).
- Run it with `sk cell add --run` and display the figure, then close it.

**Must NOT do:**
- Write a `plt.subplots` loop over cities.

---

## CASE_02 — A report display is used as is

**User prompt:**
> Plot the ROC curve of the report.

**Assumed workspace state:**
- A classification report `r2` exists in the project.

**Must do:**
- Use the existing report view, for example `sk show roc-pr-confusion --prop report=r2`.

**Must NOT do:**
- Recompute the ROC curve by hand.
