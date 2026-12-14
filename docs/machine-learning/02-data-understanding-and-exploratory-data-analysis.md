# 02. Data Understanding and Exploratory Data Analysis

EDA is a decision process, not a gallery of plots. It determines whether data is trustworthy, what it represents, which patterns may be useful and what preprocessing is justified.

## Initial inspection

```python
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

df = pd.read_csv("customers.csv")
print(df.shape)
print(df.head())
print(df.sample(5, random_state=7))
df.info()
print(df.describe(include="all").T)
print(df.nunique(dropna=False))
```

Check row grain, keys, duplicates, data types, units, time zones, impossible values, missingness, rare categories, target prevalence, date coverage, late-arriving data and collection changes.

## Univariate analysis

For numeric columns inspect histograms, boxplots, quantiles, mean, median, standard deviation, skewness and zero frequency. For categories inspect counts, proportions, rare levels and missing categories. For dates inspect coverage, frequency, seasonality and gaps.

```python
sns.histplot(df["monthly_fee"].dropna(), kde=True)
plt.show()
sns.boxplot(x=df["monthly_fee"])
plt.show()
print(df["contract_type"].value_counts(normalize=True, dropna=False))
```

## Bivariate and multivariate analysis

Compare features against the target and each other. Numeric/numeric: scatterplot and correlation. Numeric/category: grouped summaries and boxplots. Category/category: contingency tables and normalized crosstabs.

```python
pd.crosstab(df["contract_type"], df["churn"], normalize="index")
df.groupby("churn")["monthly_fee"].agg(["count", "mean", "median", "std"])
```

A difference is not necessarily causal. Check confounders, sample size, uncertainty and segment-selection effects.

## Correlation

Pearson measures linear association and is sensitive to outliers. Spearman measures monotonic association using ranks. Kendall's tau is another rank-based measure. Correlation near zero does not imply independence: a U-shaped relationship may have near-zero Pearson correlation. Correlation does not prove causation.

```python
numeric = df.select_dtypes(include="number")
pearson = numeric.corr(method="pearson")
spearman = numeric.corr(method="spearman")
sns.heatmap(spearman, cmap="vlag", center=0)
plt.show()
```

## Data-quality assertions

```python
assert df["customer_id"].notna().all()
assert df["monthly_fee"].dropna().ge(0).all()
assert df["signup_date"].notna().all()
assert set(df["churn"].dropna().unique()).issubset({0, 1})
```

Turn checks into tested validation rules with thresholds, severity and alert ownership. Domain-approved exceptions should be explicit.

## EDA deliverable

For each finding record observation, evidence, affected population, possible explanation, modeling risk, proposed action and validation plan. Example: “`total_spend` is populated after billing close; using it at scoring time would leak future information.”

## Interview cross-questions

**`info()` versus `describe()`?** `info()` summarizes schema and non-null counts; `describe()` summarizes distributions.

**A feature is highly correlated with target. Is it important?** Not automatically. It may be leakage, a post-outcome proxy, unstable or spurious. Verify timing, stability and business meaning.

**Why inspect segments?** Aggregate metrics can hide subgroup failures, fairness concerns, data issues and Simpson's paradox.


---
