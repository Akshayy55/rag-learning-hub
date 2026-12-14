# 04. Missing Data: Diagnosis, Methods and Selection

## Diagnose why values are missing

- **MCAR:** missingness is unrelated to observed or unobserved values (e.g. random sensor transmission failure).
- **MAR:** missingness depends on observed variables (e.g. income is more often missing for a known age group).
- **MNAR:** missingness depends on the missing value itself or unobserved factors (e.g. very high earners are less likely to disclose income).

A heatmap cannot prove MCAR/MAR/MNAR. Use collection-process knowledge, domain context and sensitivity analysis.

```python
missing = pd.DataFrame({
    "count": df.isna().sum(),
    "percent": df.isna().mean() * 100
}).sort_values("percent", ascending=False)

df.assign(age_missing=df["age"].isna()).groupby("age_missing")["churn"].mean()
```

Check missingness by time, source, geography, product, target and subgroup. Normalize sentinels (`-999`, blank strings, `unknown`) deliberately.

## Method selection: what to use and why

| Method | Choose when | Benefit | Risk / avoid when |
|---|---|---|---|
| Drop rows | Very few rows missing; plausibly random | Simple | Loses data; systematic missingness biases sample |
| Drop column | Feature has little value or cannot be reliably recovered | Removes unreliable input | May discard important signal; no universal % cutoff |
| Mean imputation | Roughly symmetric numeric feature; simple baseline | Fast; preserves mean | Shrinks variance; sensitive to outliers; distorts relationships |
| Median imputation | Skewed numeric feature or outliers | Robust central fill | Shrinks spread and weakens relationships |
| Mode imputation | Categorical feature | Simple | Overrepresents common category |
| Constant / Unknown | Missing state has meaning | Explicit category/value | May create artificial structure |
| Missing indicator | Missingness may carry signal | Separates missing state | Can learn unstable collection quirks |
| KNN imputation | Similar records are meaningful | Uses multivariate similarity | Needs scaling; expensive; sensitive to irrelevant features |
| Iterative / MICE | Relationships among variables support estimates | Multivariate modeling | More complex; assumptions/convergence matter |
| Forward/backward fill | Ordered series with continuity | Preserves local sequence | Can leak future values; not valid across unrelated entities |
| Interpolation | Continuous, regularly ordered series | Fills interior gaps smoothly | Can invent unrealistic values; risky for extrapolation |

## Safe workflow

1. Investigate why and when data is missing.
2. Establish a simple baseline (median/mode, optionally indicator).
3. Compare alternatives inside cross-validation.
4. Evaluate prediction quality, distribution distortion and subgroup performance.
5. Ensure missingness behavior at inference matches training assumptions.
6. Document entirely missing columns, unseen categories and source outages.

Fit imputation only on training folds. Example pipeline:

```python
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.linear_model import LogisticRegression

num_pipe = Pipeline([
    ("impute", SimpleImputer(strategy="median", add_indicator=True)),
    ("scale", StandardScaler())
])
cat_pipe = Pipeline([
    ("impute", SimpleImputer(strategy="most_frequent")),
    ("encode", OneHotEncoder(handle_unknown="ignore"))
])
prep = ColumnTransformer([
    ("num", num_pipe, numeric_features),
    ("cat", cat_pipe, categorical_features)
])
model = Pipeline([("prep", prep), ("classifier", LogisticRegression(max_iter=2000))])
```

Some estimators support NaNs natively; verify the exact version and its missing-value routing. Native support does not remove the need to understand missingness.

## Scenarios

**40% of Age is missing. Drop it?** Not automatically. Investigate mechanism, signal, subgroup patterns and availability at serving time. Compare with/without it.

**Numeric feature is highly skewed. Mean or median?** Median is a robust baseline; compare alternatives and investigate missingness mechanism.

**Time-series gaps?** Use forward fill/interpolation only if variable semantics support it and only using information available at prediction time.


---
