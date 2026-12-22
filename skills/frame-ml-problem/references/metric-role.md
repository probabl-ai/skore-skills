# Comparison metric

One metric is the comparison. An imposed name, from a client or an
existing report, wins over a metric derived from the goal.

Otherwise the role follows the goal:

- a trustworthy probability or an interval uses a proper scoring
  rule (classification: Brier or log-loss; regression: a
  distributional score such as CRPS or log-score)
- ordering cases, without a threshold, uses a ranking metric such
  as AUC
- a point label uses a thresholded metric (precision, recall, F1,
  or a cost at that threshold)
- a point prediction uses a point-error metric (MAE or RMSE)

An `intervals` goal never compares on a point-error metric: it takes
a distributional score (CRPS or log-score) or an interval score. A
single MAE or RMSE does not judge interval quality, so do not offer it
as the comparison for an intervals goal; the comparison stays one
metric. That does not forbid tracking more. An interval is usually a
pair of quantiles, and the distribution normally has a median, so a
point error on that median, plus the interval's coverage (how often the
true value falls inside it), its mean width (average top minus bottom
boundary), and a per-quantile pinball loss are diagnostics worth
recording alongside the comparison. An intervals goal with an imposed
MAE or RMSE as the comparison is a conflict to raise, not a metric to
record.

Record the role token and the metric name. Do not record a scorer
object or a constructor.
