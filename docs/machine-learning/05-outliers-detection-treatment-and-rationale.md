# 05. Outliers: Detection, Treatment and Rationale

## An outlier is a question, not an instruction to delete

An unusual observation may be a data error, valid rare event, new regime or the signal of interest. Detect first; investigate source, units, related fields, time sequence and domain rules before treatment.

## Detection methods

| Method | How it works | Good for | Limitation |
|---|---|---|---|
| Domain rules | Explicit physical/business bounds | Impossible values | Requires domain knowledge |
| IQR fences | Q1−1.5×IQR; Q3+1.5×IQR | Univariate screening; robust to skew compared with z-score | Not multivariate; flags valid tails |
| Z-score | Standard deviations from mean | Roughly normal numeric data | Mean/std distorted by outliers; weak for skew |
| Modified z-score | Median and MAD-based score | Robust univariate screening | Threshold remains heuristic |
| Percentiles | Flag below/above selected quantiles | Operational tail review | Cutoff is arbitrary unless policy-based |
| Isolation Forest | Random partitions isolate unusual rows | Multivariate anomaly screening | Score is not probability; tune contamination |
| Local Outlier Factor | Compares local density to neighbors | Local-density anomalies | Sensitive to neighbors and scaling |
| One-Class SVM | Learns a boundary around normal data | Some high-dimensional settings | Scaling/kernel sensitive; can be costly |
| Robust covariance | Models elliptical multivariate structure | Approximately Gaussian-like clusters | Poor for multimodal/non-elliptical data |

## IQR and z-score

```python
q1 = train_df["amount"].quantile(0.25)
q3 = train_df["amount"].quantile(0.75)
iqr = q3 - q1
lower, upper = q1 - 1.5 * iqr, q3 + 1.5 * iqr
flag = (train_df["amount"] < lower) | (train_df["amount"] > upper)
```

The 1.5 multiplier is a conventional screen, not a universal rule. Z-score is `(x−mean)/std`; `|z|>3` is a heuristic when normality is plausible. Modified z-score uses `0.6745 × (x−median)/MAD`; around 3.5 is a common screen. Handle MAD=0.

## Treatment: what and why

| Treatment | Choose when | Trade-off |
|---|---|---|
| Correct source error | Evidence identifies wrong value/unit | Best when correction is verifiable; never guess |
| Remove row | Invalid record cannot be repaired | Can bias data if invalidity is systematic |
| Cap / winsorize | Extreme valid magnitude destabilizes sensitive model | Compresses genuine extremes; learn caps on train only |
| Transform | Heavy skew / multiplicative scale | Changes interpretation; log has domain restrictions |
| Robust scaling | Need scale resistant to extremes | Does not remove outliers |
| Robust loss/model | Large residuals expected | May reduce sensitivity to tail errors |
| Segment separately | Distinct populations have different mechanisms | More complexity, fewer samples |
| Keep unchanged | Tail is valid and important | Select robust model/metric as appropriate |

Capping example: compute 1st/99th percentile on training data, then apply the same learned limits to validation/test/production. Put this in a transformer inside a Pipeline for CV.

## Model sensitivity

OLS with squared loss is sensitive to large residuals; inspect leverage and influence, not just extreme feature values. MAE/Huber/quantile loss can be more robust depending on objective. Distance methods (KNN, K-Means, RBF SVM) are sensitive to scale and extreme points. Trees do not require scaling but can still be influenced by outliers.

## Scenarios

**A bank transaction is 100× larger than usual. Delete it?** No. It may be valid or fraudulent and could be the most important signal. Verify it and preserve valid events.

**IQR flags 8% of rows. Too many?** Not enough information. Inspect skew, domain and segments; IQR flags are not automatic deletion instructions.


---
