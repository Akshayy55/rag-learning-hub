# Machine Learning: Zero to Production


---

# Machine Learning Handbook: Zero to Production

A practical textbook for Data Analytics, EDA, statistics, data preparation, classical ML, regression, classification, forecasting, evaluation, deployment and monitoring.

!!! info "How to study"
    For every method, learn: what problem it solves, assumptions, when to use it, when not to use it, failure modes and how to validate it. Do not apply techniques as a blind checklist.

## Learning path

1. Business problem framing and analytics.
2. Data understanding and exploratory data analysis.
3. Statistics, probability and experiments.
4. Missing values, outliers and class imbalance.
5. Feature engineering and leakage-safe preprocessing.
6. ML foundations and classification algorithms.
7. Regression from target definition to diagnostics.
8. Unsupervised learning and dimensionality reduction.
9. Forecasting and time-series validation.
10. Evaluation, explainability and model selection.
11. Production deployment, monitoring and retraining.
12. Scenario-based interview preparation.

## End-to-end lifecycle

```mermaid
flowchart TD
 A[Business problem] --> B[Define target, unit, time and action]
 B --> C[Collect and validate data]
 C --> D[EDA and data-quality checks]
 D --> E[Correct train/validation/test split]
 E --> F[Fit preprocessing on training data]
 F --> G[Baseline and feature engineering]
 G --> H[Train and tune candidates]
 H --> I[Evaluate on untouched test data]
 I --> J{Meets business and risk criteria?}
 J -- No --> D
 J -- Yes --> K[Package and deploy]
 K --> L[Monitor data, predictions and outcomes]
 L --> M[Maintain, retrain or roll back]
```

## Running example: customer churn

Assume one row represents a customer-account at a scoring date. Features include tenure, monthly fee, support tickets in the previous 30 days, days since last login and contract type. Target: whether the account cancels in the next 30 days.

Before modeling, define the prediction time, target window, cancellation event, eligible population, feature availability, action after scoring and business success metric. Every feature must be knowable at scoring time. A feature created after cancellation is leakage even if it predicts churn perfectly.

## Four questions for every model

- What does the model learn and optimize?
- What assumptions does it make about data or relationships?
- Why choose it over a simpler alternative?
- How will it be evaluated in a way that mimics deployment?


---

# 01. Data Analytics and ML Problem Framing

## Analytics versus machine learning

Data analytics describes, diagnoses and communicates what happened and why. Machine learning learns patterns to predict, rank, classify, recommend or automate decisions. Analytics usually precedes ML: if the business process and KPI are misunderstood, a model may optimize the wrong outcome.

| Type | Question | Example |
|---|---|---|
| Descriptive | What happened? | Churn was 4.8% last month |
| Diagnostic | Why might it have happened? | Churn rose among monthly-contract accounts |
| Predictive | What may happen? | Which accounts may churn next month? |
| Prescriptive | What action should we take? | Which accounts should receive an offer under a fixed budget? |

## Translate a request into an ML task

Clarify: What is a customer/account? What event counts as churn? At what time is prediction made? What is the forecast horizon? What action follows the score? What is more costly: a false alert or a missed churner? What privacy, fairness, latency and explainability constraints apply?

A target definition might be: `churn_next_30d = 1` if an account active at scoring time becomes cancelled during the following 30 days, else 0. Document exclusions and edge cases.

## Grain, keys and joins

The grain is what one row represents: customer, transaction, device-hour or customer-month. Mixing grains creates duplication and leakage. Check key uniqueness and row multiplication after joins.

```sql
SELECT customer_id, COUNT(*) AS n
FROM customers
GROUP BY customer_id
HAVING COUNT(*) > 1;
```

If the grain is customer-month, define a stable `customer_id, scoring_month` key. Repeated entities may require group-based splitting so the same entity does not appear in both training and test.

## KPI definition

Every KPI needs a numerator, denominator, population, time window and owner. For example, churn rate is not meaningful without defining eligible customers and the time interval. Model metrics are intermediate; business outcomes may include retained margin, intervention cost, contact capacity and customer experience.

## Useful SQL analytics patterns

```sql
SELECT DATE_TRUNC('month', order_date) AS month,
       COUNT(DISTINCT order_id) AS orders,
       SUM(net_amount) AS revenue,
       SUM(net_amount) / NULLIF(COUNT(DISTINCT order_id), 0) AS avg_order_value
FROM orders GROUP BY 1 ORDER BY 1;
```

```sql
SELECT region, customer_id, revenue,
       DENSE_RANK() OVER (PARTITION BY region ORDER BY revenue DESC) AS region_rank
FROM customer_revenue;
```

## Common analytical traps

- **Simpson's paradox:** an aggregate trend can reverse after splitting by a confounding group.
- **Survivorship bias:** analyzing only active customers excludes customers who left.
- **Selection bias:** observed records do not represent the target population.
- **Correlation versus causation:** association alone does not prove an intervention causes a change.
- **Denominator drift:** KPI movement may come from a changed eligible population.

## Interview cross-questions

**A stakeholder asks for 99% accuracy.** Explain that metric choice depends on error costs, prevalence and action. Show confusion-matrix counts, precision/recall, calibration and expected business value.

**How do you know ML is needed?** Test whether a rule, dashboard or simpler statistical model solves the problem more transparently and cheaply. ML is justified when measurable decision improvement offsets lifecycle cost and risk.

**What if target definition changes?** Version the label logic, rebuild labels consistently and reassess historical comparability; do not silently mix definitions.


---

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

# 03. Statistics and Probability for Data Science

## Population, sample and sampling

A population is the full group of interest; a sample is the subset observed. Sampling bias occurs when selection systematically excludes or overrepresents groups. Methods include simple random, stratified, cluster, systematic and convenience sampling. Stratification ensures representation of important subgroups; cluster sampling selects natural groups and may increase sampling variance.

## Central tendency and spread

- Mean: arithmetic average; sensitive to extremes.
- Median: 50th percentile; robust to extremes.
- Mode: most frequent value; useful for categories.
- Range: max minus min; sensitive to extremes.
- IQR: Q3 − Q1; robust central spread.
- Variance: average squared deviation (population) or sample estimate.
- Standard deviation: square root of variance, in original units.
- MAD: median absolute deviation; robust spread estimate.

Use mean/std for roughly symmetric distributions. Use median/IQR for skewed or outlier-heavy data. State whether population or sample formula is used.

## Probability foundations

For events A and B: complement `P(not A)=1−P(A)`; addition `P(A∪B)=P(A)+P(B)−P(A∩B)`; conditional `P(A|B)=P(A∩B)/P(B)`; independence `P(A∩B)=P(A)P(B)`; Bayes `P(A|B)=P(B|A)P(A)/P(B)`. Mutually exclusive events cannot happen together; independent events do not change each other's probability.

## Common distributions

| Distribution | Meaning | Example |
|---|---|---|
| Bernoulli | One binary trial | Churn / no churn |
| Binomial | Success count in n independent trials | Conversions among visitors |
| Poisson | Event count per fixed exposure under assumptions | Tickets per hour |
| Normal | Continuous symmetric distribution | Approximate measurement noise |
| Exponential | Waiting time between Poisson events | Time between arrivals |
| Uniform | Equal density over interval | Idealized random draw |
| t | Heavier-tailed normal-like family | Small-sample mean inference |
| Chi-square | Nonnegative test-statistic distribution | Categorical association test |

## Central Limit Theorem

Under suitable conditions, the sampling distribution of a standardized sample mean approaches normality as sample size grows. It does **not** say raw data becomes normal. Dependence, heavy tails and extreme distributions may require larger samples or robust methods.

## Confidence intervals

A 95% frequentist confidence-interval procedure has 95% coverage over repeated samples under its assumptions. It is not strictly correct to say there is a 95% probability that a fixed parameter lies in the already-computed interval. Report estimate, interval, sample size and method. Statistical significance is not practical importance.

## Hypothesis testing

1. Define null H0 and alternative H1 before inspecting results.
2. Choose significance level α and a test matching design and assumptions.
3. Compute statistic and p-value.
4. Report effect size and confidence interval, not p-value alone.
5. Consider multiple testing and statistical power.

A p-value is the probability, assuming H0 and test assumptions, of observing a result at least as extreme as the one obtained. It is not the probability H0 is true.

## Which statistical test and why?

| Question | Candidate | Important caveat |
|---|---|---|
| One sample mean vs fixed value | One-sample t-test | Independence and mean-inference assumptions |
| Two independent means | Welch two-sample t-test | Does not require equal variances |
| Before/after same subjects | Paired t-test | Analyze paired differences |
| Means across 3+ groups | ANOVA / Welch ANOVA | Post-hoc comparisons and assumptions |
| Two categorical variables | Chi-square | Fisher exact for small 2×2 counts |
| Two independent ordinal/non-normal groups | Mann–Whitney U | Tests rank/distribution difference, not automatically medians |
| Paired ordinal/non-normal data | Wilcoxon signed-rank | Difference symmetry matters |
| Linear association | Pearson | Outlier-sensitive, linear relation |
| Monotonic association | Spearman | Rank-based, not causal |

## Type I, Type II error and power

Type I: reject true null (α). Type II: fail to reject false null (β). Power = 1−β. Power increases with sample size, effect size and lower noise. Plan sample size around a meaningful minimum detectable effect.

## A/B testing

Randomly assign eligible units to control/treatment. Predefine primary metric, guardrails, analysis window and stopping plan. Check sample-ratio mismatch, exposure logging, novelty effects, interference and multiple comparisons. Avoid peeking/stopping at p<0.05 unless using a valid sequential design. Randomization supports causal estimates when correctly implemented and assumptions hold.

## Interview traps

- p=0.03 does not mean 97% probability treatment works.
- No significance does not prove no effect; study may be underpowered.
- Large sample does not make every difference practically important.
- Correlation does not establish causation.


---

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

# 06. Imbalanced Classification: Sampling, Weights and Thresholds

## Understand the objective

If only 0.5% of transactions are fraud, a model predicting “not fraud” for every row achieves 99.5% accuracy and zero fraud recall. First decide whether imbalance is actually preventing the business objective. Choose based on false-positive/false-negative costs, ranking quality, alert capacity and prevalence.

## Evaluation

Use confusion matrix, precision, recall, F1/F-beta, PR-AUC, ROC-AUC, balanced accuracy, specificity, MCC and calibration as appropriate. PR-AUC is often more informative for rare positives; its baseline depends on prevalence. ROC-AUC may look strong while precision remains operationally poor.

## Methods and when to use them

| Method | Mechanism | Useful when | Risks |
|---|---|---|---|
| Class weights | Increase minority-class loss penalty | Estimator supports weights | Can distort probability calibration; tune weights |
| Random oversampling | Duplicate minority examples | Small data/simple baseline | Overfits duplicates; increases training size |
| Random undersampling | Remove majority examples | Huge majority class/compute constraints | Discards useful majority variation |
| SMOTE | Interpolate minority neighbors | Numeric space with meaningful neighbors | Synthetic samples may be unrealistic; sensitive to noise |
| SMOTENC | SMOTE for mixed numeric/categorical data | Mixed tabular features | Requires correct categorical specification |
| ADASYN | More synthetic examples near difficult regions | Explore hard minority regions | Can amplify noise/outliers |
| Tomek Links / ENN | Remove ambiguous/near-neighbor points | Clean overlapping boundaries | May remove informative borderline samples |
| Hybrid sampling | Combine over/undersampling/cleaning | Evidence supports combination | More complexity and tuning |
| Threshold moving | Change probability cutoff | Ranking is useful but default cutoff is wrong | Does not improve ranking |
| Anomaly detection | Learn normal behavior with few positive labels | Rare/evolving events with scarce labels | Different setup; control false alarms |

## Correct order: split first

Never resample the complete dataset before train/test split. Synthetic neighbors can cross the boundary and cause optimistic evaluation. Use an imbalanced-learn Pipeline so resampling occurs only inside training folds.

```python
from imblearn.pipeline import Pipeline as ImbPipeline
from imblearn.over_sampling import SMOTE
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression

pipe = ImbPipeline([
    ("scale", StandardScaler()),
    ("smote", SMOTE(random_state=42)),
    ("model", LogisticRegression(max_iter=2000))
])
# Evaluate with StratifiedKFold on training data only.
```

Scaling before neighbor-based SMOTE is often important. For mixed categories use SMOTENC or compare class weights. Test/validation data should normally retain natural deployment prevalence.

## Threshold and cost

A probability is not a final decision. The default 0.5 is not automatically optimal. Select threshold on validation data using expected cost, minimum recall at acceptable precision, F-beta or top-N capacity. Lowering threshold usually raises recall and false positives; raising it usually raises precision and missed positives.

Expected cost can be represented as `C_FP × FP + C_FN × FN`, extended with review/intervention costs and benefits. Threshold is part of the deployed decision policy and should be versioned.

## Interview scenarios

**Oversampling or undersampling?** Neither is universally best. Oversampling retains majority information but may overfit; undersampling is faster but discards majority variation. Compare with class weights and thresholding.

**Does SMOTE always improve recall?** No. It may reduce precision, create unrealistic examples or worsen generalization. Validate against naturally distributed data.

**Should test data be balanced?** Usually not. It should represent deployment prevalence unless a different sampling design is explicitly corrected for.


---

# 07. Feature Engineering and Selection

## Principles

A feature should be available at prediction time, stable, consistently computed in training/production and add signal beyond existing inputs. Prefer clear semantics and maintainable lineage.

Examples: `days_since_last_login` instead of raw timestamp; tickets per active month instead of raw ticket count; spend change over three months; tenure from signup date; calendar features where seasonality is plausible. Protect ratios against zero denominators.

## Numeric transformations

- **Log/log1p:** compress positive right tails; `log1p(x)` handles zero but not values below −1.
- **Square root:** moderate compression for nonnegative counts.
- **Box-Cox:** positive data only; **Yeo-Johnson:** supports zero/negative values.
- **Binning:** easier interpretation but loses information and creates boundary artifacts.
- **Ratios/rates:** normalize counts by exposure; define zero-denominator behavior.
- **Interactions:** represent combined effects; add only when justified and validated.

## Categorical encoding: choose and why

| Method | Best use | Caution |
|---|---|---|
| One-hot | Nominal, low/moderate cardinality | Wide sparse matrices for high cardinality |
| Ordinal | Categories have true order | Never invent order for nominal values |
| Target/mean | High cardinality | Leakage risk; use out-of-fold and smoothing |
| Frequency | Frequency itself is informative | Compute from training only |
| Hashing | Very high cardinality/streaming | Collisions reduce interpretability |
| Native categorical | Estimator supports it | Follow model-specific rules |

## Feature selection versus extraction

Selection retains original features; extraction transforms them (PCA is a common example).

- Filter: variance threshold, correlation, mutual information, statistical tests.
- Wrapper: RFE/sequential selection; repeatedly fits models and can be costly.
- Embedded: L1 regularization and tree-based methods.
- Model-agnostic: permutation importance and SHAP analysis.

Do selection within training folds. Impurity importance may favor high-cardinality features; permutation importance can be misleading with correlated inputs.

## Leakage-safe pipelines

Use `Pipeline` and `ColumnTransformer` so imputation, encoding, scaling and feature selection are fit only on training folds. Apply the fitted transform unchanged at inference. Store schema, feature order, units and unknown-category behavior.

Feature importance is not causality. Predictive features may not cause outcomes; importance changes with sample/model and correlated inputs. Use domain reasoning and causal design for intervention questions.

## Interview cross-questions

**Low univariate correlation but improves a tree?** It may have nonlinear or interaction signal. Evaluate by CV and permutation/SHAP rather than filtering only by Pearson correlation.

**What is target-encoding leakage?** A row's target influences its own encoded feature. Use out-of-fold encoding and smoothing; fit final mapping on training data only.


---

# 08. ML Foundations, Validation and Generalization

## Learning objective

A supervised dataset has features X and target y. A model fθ maps X to predictions. Training chooses parameters θ to minimize average loss plus a complexity penalty: `Objective(θ) = average_loss(y, fθ(X)) + λ × penalty(θ)`. Training fit is not the final goal; performance on future unseen data is.

## Train, validation and test

- Training: fit model parameters and preprocessing.
- Validation / cross-validation: choose model, features, hyperparameters and threshold.
- Test: final estimate after decisions are frozen.

A split such as 80/20 is only a starting point. Small datasets may need nested CV; temporal data needs chronological splitting.

## Select split strategy

| Data structure | Split | Reason |
|---|---|---|
| IID rows | Random | Approximate same generating process |
| Imbalanced classes | Stratified | Preserve class proportions |
| Repeated entities | Group | Keep entity out of both sets |
| Time series | Chronological / rolling origin | Avoid future-to-past leakage |
| Spatial data | Spatial blocks | Reduce geographic leakage |
| User/device events | Group and/or time | Prevent identity/time leakage |

## Cross-validation

K-fold uses each fold once as validation. Stratified K-fold preserves class ratios. Group K-fold keeps groups separate. Time-series split trains on past and validates later. Choose the scheme that mimics deployment.

## Overfitting, underfitting and bias–variance

- **Underfitting:** training and validation both poor; model too simple, features weak, regularization too strong or optimization incomplete.
- **Overfitting:** training much better than validation; excessive flexibility, noise, small sample, leakage or split mismatch may be responsible.
- **Bias:** systematic error from restrictive assumptions.
- **Variance:** sensitivity to the particular training sample.

Fix the cause: simplify/regularize, improve features, add representative data, early-stop, reduce leakage or correct validation. More data does not fix a wrong target definition.

## Regularization

- L1/Lasso: `λΣ|βj|`; can drive coefficients to zero, yielding sparse solutions.
- L2/Ridge: `λΣβj²`; smoothly shrinks coefficients and stabilizes correlated predictors.
- Elastic Net: combines L1/L2; useful when sparsity and correlated groups both matter.

Scaling matters for many regularized linear models. Tune λ with validation/CV.

## Hyperparameter tuning

Grid search tests every specified combination; random search samples combinations and often explores broad spaces efficiently; Bayesian optimization uses prior trials to guide future trials. Nested CV can estimate the whole model-selection procedure on limited data. Never tune against final test set.

## Reproducibility

Track dataset version, split IDs, code commit, dependencies, feature schema, parameters, metrics and artifacts. Seeds help reproduce randomized steps but do not make an invalid split valid or guarantee deterministic hardware execution.


---

# 09. Classification Algorithms: Intuition to Advanced Use

Classification predicts a discrete class or class probability. Select by data size, feature types, nonlinearity, interpretability, latency, calibration and maintenance.

## Logistic Regression

For binary classification, `z = β0 + β1x1 + ... + βpxp`; sigmoid `p=1/(1+e^-z)` maps score to probability. It models log-odds linearly: `log(p/(1-p))=z`. Training typically minimizes binary cross-entropy plus optional regularization. A coefficient is change in log-odds per feature unit, holding modeled variables fixed; `exp(coef)` is an odds ratio under the model specification, not automatically a causal effect.

Important components: `C` is inverse regularization strength in scikit-learn (smaller C = stronger regularization); `penalty` selects L1/L2/elastic-net where solver supports it; solver controls optimization; `class_weight` changes class loss contribution; `max_iter` controls iteration limit; decision threshold is selected separately. Check convergence and calibration. Assumptions include linearity in log-odds and suitable observation structure; add splines/interactions for nonlinear effects. Features do not need to be normally distributed.

```python
from sklearn.linear_model import LogisticRegression
model = LogisticRegression(C=1.0, penalty="l2", class_weight="balanced",
                           solver="lbfgs", max_iter=2000)
model.fit(X_train, y_train)
probability = model.predict_proba(X_valid)[:, 1]
```

## Decision Tree Classifier: exact split logic

A tree recursively partitions feature space. At a node it considers candidate feature/threshold splits and chooses the one with greatest weighted impurity reduction, subject to constraints. Leaves predict class (often majority class) or probabilities based on class frequencies.

For class proportions p₁…pK:

- Gini: `G = 1 − Σ p_k²`.
- Entropy: `H = −Σ p_k log₂(p_k)`; define `0 log 0 = 0`.
- Misclassification impurity: `1 − max(p_k)`; less sensitive to changes, less commonly used for split growth.

For split into left/right children:

`Weighted impurity = (nL/n) I(L) + (nR/n) I(R)`

`Impurity decrease = I(parent) − weighted impurity`.

The split with the largest valid decrease is chosen. This is a greedy local choice, not a guarantee of globally optimal tree.

### Worked example

Parent: 10 rows, 5 churn and 5 non-churn. Gini = `1 − 0.5² − 0.5² = 0.5`. Candidate A creates children 4/1 and 1/4; each child Gini is 0.32, weighted Gini 0.32, decrease 0.18. Candidate B creates two 5/5 children; weighted Gini 0.5, decrease 0. Candidate A wins.

For numeric features, candidate thresholds are between sorted distinct values; optimized implementations avoid naively evaluating all possibilities. For each threshold, rows are partitioned, child impurity is weighted by sample count and the reduction is compared. `max_features` can limit features considered. Categorical handling depends on estimator/encoding.

### Tree parameters and why they matter

| Parameter | Purpose | Too permissive / restrictive |
|---|---|---|
| `criterion` | Gini, entropy/log-loss depending on library | Changes split scoring |
| `max_depth` | Maximum path length | Deep overfits; shallow underfits |
| `min_samples_split` | Minimum rows needed to split | Larger constrains complexity |
| `min_samples_leaf` | Minimum rows in leaf | Larger smooths predictions/reduces variance |
| `max_leaf_nodes` | Maximum leaf count | Limits complexity |
| `max_features` | Features considered per split | Adds randomness/reduces search |
| `ccp_alpha` | Cost-complexity pruning | Higher value prunes more |
| `class_weight` | Class-specific loss weights | Helps imbalance; changes probabilities |

Pre-pruning stops growth early. Post-pruning grows then removes branches. Cost-complexity pruning balances training impurity and number of leaves; select pruning strength by validation/CV. Trees are interpretable and handle nonlinear interactions without scaling, but single trees are unstable/high-variance and may favor features with many split points.

```python
from sklearn.tree import DecisionTreeClassifier
model = DecisionTreeClassifier(criterion="gini", max_depth=5,
    min_samples_split=20, min_samples_leaf=10,
    class_weight="balanced", random_state=42)
model.fit(X_train, y_train)
```

## Random Forest and Extra Trees

Random Forest trains trees on bootstrap samples and random feature subsets; classification aggregates votes/probabilities. Averaging decorrelated trees reduces variance. Controls: `n_estimators`, `max_features`, `max_depth`, `min_samples_leaf`, `bootstrap`, `max_samples`, `class_weight`, `oob_score`. More trees stabilize estimates but increase compute. OOB estimates are useful diagnostics, not a replacement for representative test data.

Extra Trees add more randomness to split thresholds; may reduce variance/speed training but can increase bias.

## SVM

SVM seeks a maximum-margin separating hyperplane. C trades margin width against training violations. Kernels (linear, polynomial, RBF) create nonlinear boundaries. RBF gamma controls locality: high gamma creates more complex boundaries; low gamma smoother. Scale features and tune C/gamma. Kernel SVM can be expensive on large datasets; probability calibration is separate.

## KNN

KNN predicts using nearest training points. `n_neighbors`, distance metric, weights and scaling are critical. Small K has high variance; large K smooths and can underfit. Prediction may be slow and high-dimensional distances become less informative.

## Naive Bayes

Uses Bayes with conditional-independence assumptions between features given class. Gaussian NB for continuous values, Multinomial NB for counts/frequencies, Bernoulli NB for binary features. Fast and useful in some text tasks; independence assumption is often unrealistic and probabilities may be poorly calibrated.

## Gradient Boosting, XGBoost, LightGBM, CatBoost

Boosting adds learners sequentially to improve current objective, often fitting negative-gradient/residual structure. It models complex interactions but needs regularization. Key controls: number of trees, learning rate, depth/leaves, row/column subsampling, minimum child samples/weight, regularization and early stopping. Lower learning rate generally needs more iterations.

- XGBoost: regularized gradient-boosted trees with efficient split finding and missing-value handling.
- LightGBM: histogram learning and leaf-wise growth; control leaves/depth to avoid overfit.
- CatBoost: ordered boosting and native categorical handling; follow its data conventions.

## Selection guide

| Situation | Candidates | Caution |
|---|---|---|
| Transparent baseline | Logistic regression, shallow tree | May miss nonlinearities |
| Nonlinear tabular | Random Forest, gradient boosting | Tune and check stability |
| Sparse text | Linear SVM, logistic, Naive Bayes | Sparse matrix support matters |
| Small/medium scaled data | SVM, KNN | Compute and scaling |
| Categorical-heavy data | CatBoost or one-hot + boosting | Category leakage/cardinality |
| Need calibrated probability | Logistic or calibrated model | Verify calibration on natural prevalence |

## Cross-questions

**Why did a tree choose `tenure < 90`?** It gave the largest weighted impurity reduction among candidates at that node under available data and constraints; it does not prove tenure causes churn.

**Does RF importance mean causal importance?** No. It measures model reliance under a chosen importance definition; correlated features can share/mask importance.

**Why can boosting overfit?** Excessive iterations/depth/leaves, high learning rate, weak regularization, noise or leakage. Use early stopping and valid splits.


---

# 10. Regression: Complete Workflow from Data to Diagnostics

Regression predicts a continuous value such as price, demand, claim amount or delivery time. Start by defining target, unit, horizon and error cost—not by choosing an algorithm.

## Define the target and baseline

Clarify units, allowed range, prediction time, aggregation level and whether target is positive, bounded, zero-inflated, censored or heavy-tailed. Decide whether you need a point, interval, quantile or full distribution forecast.

Always compare against a baseline: mean predictor for squared-error objective, median for absolute-error objective, last value/seasonal naive for forecasting, or current business rule. A complex model that cannot beat a meaningful baseline is not useful.

## Linear Regression from first principles

For one feature: `ŷ=b0+b1x`. For multiple features: `ŷ=Xβ`. Ordinary Least Squares minimizes `Σ(yi−ŷi)²`. Under full-rank conditions the solution is `(XᵀX)⁻¹Xᵀy`; practical solvers use stable matrix factorizations. A slope describes predicted change per unit increase holding other included variables fixed; it is not automatically causal.

### OLS assumptions and diagnostics

1. Correct conditional-mean specification / linearity in parameters.
2. Independent errors/observations for classical inference; time/spatial dependence needs treatment.
3. No perfect multicollinearity.
4. Constant error variance for classical standard errors (homoscedasticity).
5. Normal errors matter mainly for exact small-sample inference, not as a requirement for unbiased coefficients under other conditions.
6. Exogeneity: predictors uncorrelated with error for unbiased coefficient interpretation.

Inspect residual vs fitted, Q-Q plot, residual autocorrelation, heteroscedasticity, leverage and influence. High R² does not prove assumptions.

## Regression algorithm selection

| Model | Core idea | Use when | Main caution |
|---|---|---|---|
| OLS | Minimize squared residuals | Interpretable linear baseline | Outlier-sensitive; inference assumptions |
| Ridge | L2-shrink coefficients | Correlated features/stability | Usually not sparse |
| Lasso | L1 penalty | Sparse feature selection | May select one among correlated features unpredictably |
| Elastic Net | L1 + L2 | Sparse and correlated features | Tune strength and mix |
| Polynomial | Add powers/interactions | Curved relationships | High degree overfits |
| Decision Tree | Split to reduce target variance | Thresholds/interactions | Piecewise constant, unstable |
| Random Forest | Average trees | Nonlinear tabular data | Poor extrapolation beyond observed range |
| Gradient Boosting | Sequential loss improvement | Strong tabular accuracy | Tune depth/rate/iterations |
| SVR | Epsilon-insensitive margin | Smaller scaled nonlinear data | Scaling and compute |
| KNN regression | Average neighbors | Local smooth patterns | Distance curse; weak extrapolation |
| GAM/splines | Smooth additive effects | Nonlinear but interpretable | Interactions may need explicit terms |
| Quantile regression | Predict conditional quantile | Asymmetric costs/intervals | Quantiles can cross |

## Loss functions and metrics

- MSE: squares residuals; heavily penalizes large errors.
- RMSE: square root MSE; same unit as target.
- MAE: average absolute error; more robust to extreme residuals.
- Huber: quadratic for small residuals, linear for large; compromise.
- Pinball/quantile loss: asymmetric penalty for a chosen quantile.
- MAPE: unstable/undefined near zero and problematic for zero/negative targets.
- sMAPE: alternative percentage metric but has edge-case issues.
- MASE: scales forecast error against a naive benchmark when denominator is valid.

`R²=1−SS_res/SS_tot`; test R² can be negative if worse than predicting the test mean. Adjusted R² penalizes predictor count in linear-model context; it is not universal model selection.

Choose loss by business cost. If underforecasting costs more, a higher conditional quantile may be suitable. Report metrics in original units and compare against baseline and segments.

## Residual diagnostics

Residual `e=y−ŷ`. No systematic structure is desirable for many classical models. Curvature suggests missing nonlinear structure; funnel shape suggests heteroscedasticity; clusters suggest omitted segments; temporal patterns suggest autocorrelation. Use leverage and Cook's distance to investigate influential OLS points; do not automatically delete them.

## Multicollinearity

Highly correlated predictors make coefficient estimates unstable and standard errors large. Diagnose using correlation, VIF and coefficient stability. Options: remove/merge redundant variables, collect more data, use Ridge/Elastic Net or domain-driven features. It may matter less for pure prediction than coefficient interpretation but can reduce stability.

## Nonlinearity and transformations

Use residual plots, partial dependence/ICE, domain knowledge and validation to consider log/power transforms, splines, polynomial terms, interactions or trees. Transforming target changes error geometry. If training on log(y), naive exponentiation may bias predictions; evaluate/correct back-transform in original units.

## Heteroscedasticity

If residual variance changes with fitted values, classical standard errors may be wrong. Consider robust standard errors for inference, target transforms, weighted least squares when variance structure is defensible, or alternative loss/model. Do not use WLS without a justified variance model.

## Leakage-safe regression pipeline example

```python
from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

X = df.drop(columns=["target_amount"])
y = df["target_amount"]
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42)
num = X_train.select_dtypes(include="number").columns
cat = X_train.select_dtypes(exclude="number").columns
prep = ColumnTransformer([
    ("num", Pipeline([("impute", SimpleImputer(strategy="median")),
                       ("scale", StandardScaler())]), num),
    ("cat", Pipeline([("impute", SimpleImputer(strategy="most_frequent")),
                       ("encode", OneHotEncoder(handle_unknown="ignore"))]), cat)
])
reg = Pipeline([("prep", prep), ("model", Ridge(alpha=1.0))])
reg.fit(X_train, y_train)
pred = reg.predict(X_test)
print("MAE", mean_absolute_error(y_test, pred))
print("RMSE", mean_squared_error(y_test, pred) ** 0.5)
print("R2", r2_score(y_test, pred))
```

For time-dependent data replace random split with chronological validation. Fit preprocessing inside CV.

## Regression scenarios

**R²=0.95 but MAE is high:** R² is relative to target variance; inspect units, baseline, segments and residuals.

**Train RMSE low, test high:** investigate overfit, leakage, split mismatch, drift and target outliers; then regularize/simplify or improve data/validation.

**Many zeros and long positive tail:** consider two-part/hurdle model (nonzero probability plus positive-value regression), Tweedie/Gamma where assumptions fit, or quantile/robust methods.

**Prediction must be nonnegative:** consider a distribution/link with nonnegative support or careful transformation. Do not blindly clip without measuring bias.


---

# 11. Unsupervised Learning and Dimensionality Reduction

## Clustering is exploratory, not ground truth

Clustering groups observations under a chosen similarity/distance definition. Cluster IDs are arbitrary; interpret, validate and test stability. There may be no natural clusters.

## K-Means

K-Means minimizes within-cluster sum of squared distances to centroids. Steps: choose K, initialize centroids, assign each point to nearest centroid, recompute means and repeat. Scale features and use multiple initializations (`n_init`).

Choose K using elbow plot, silhouette, stability, business utility and interpretability. No single metric reveals a uniquely true K. K-Means assumes compact roughly spherical clusters and is sensitive to outliers and initialization.

## Alternatives

| Method | Useful when | Limitation |
|---|---|---|
| Hierarchical | Need nested dendrogram; small/medium data | Linkage/distance choices; cost |
| DBSCAN | Arbitrary shapes and noise | Sensitive to eps/min_samples; varying density is difficult |
| HDBSCAN | Varying density, noise-aware clusters | More parameters/interpretation |
| Gaussian Mixture | Soft probabilistic elliptical clusters | Distributional assumptions and local optima |
| Spectral | Non-convex graph structures | Similarity graph and scalability |

## Validation

Internal: silhouette, Davies–Bouldin, Calinski–Harabasz. External (when labels exist): adjusted Rand index and normalized mutual information. Also inspect cluster size, stability across samples/seeds, feature profiles and actionability.

## PCA

Principal Component Analysis finds orthogonal directions capturing maximum variance. Center features; scaling is usually needed when units/ranges differ. Components are linear combinations of original features. Explained variance helps choose dimension count, but retained variance does not guarantee retained target signal.

Fit PCA on training data only, then transform validation/test. It can reduce dimension and multicollinearity but reduces direct interpretability. PCA is unsupervised and does not use y.

## Anomaly detection

Methods include domain rules, robust statistics, Isolation Forest, Local Outlier Factor, One-Class SVM and autoencoders. Validate with expert review, labels where available, alert volume and false-positive burden. An anomaly score is not automatically a calibrated probability of fraud.


---

# 12. Forecasting and Time-Series Modeling

## Forecasting is not random-split regression

Time series are ordered and often dependent. Predict the future using only information available at the forecast origin. Random splitting can leak future patterns into training and produce unrealistic scores.

Define series grain (product-day/store-week), forecast origin, horizon, frequency, target aggregation, known-future features and exogenous variables. A promotion can be a known-future feature only if its schedule was known at prediction time.

## Components

- Trend: long-term direction.
- Seasonality: repeating pattern at a known period.
- Cycles: longer fluctuations without fixed period.
- Residual/noise: remaining variation.
- Level: baseline magnitude.
- Structural break: abrupt process change.

Plot series, rolling mean/std, seasonal subseries, ACF/PACF and decomposition where useful. Decomposition is diagnostic, not causal proof.

## Stationarity and differencing

Weak stationarity means stable mean, variance and autocovariance over time. ARMA-family methods often require stationarity after transformation/differencing. Differencing can address trend; over-differencing loses signal and creates artificial autocorrelation. ADF tests unit-root null; KPSS uses stationarity as null. Interpret alongside plots and structural-break awareness.

## Baselines

Always compare naive (next equals latest), seasonal naive (repeat last season), mean/median where appropriate and drift (extrapolate average historical change). A sophisticated model must beat a meaningful baseline.

## Classical forecasting methods

- Moving average smooths noise with a rolling window but lags turning points.
- Simple Exponential Smoothing models level.
- Holt adds trend.
- Holt-Winters adds seasonality: additive if seasonal amplitude is roughly constant; multiplicative if it scales with level.
- AR(p): current value depends on p past values.
- MA(q): current value depends on current/past shocks.
- ARMA(p,q): combines AR and MA for stationary series.
- ARIMA(p,d,q): difference d times, then ARMA structure.
- SARIMA(p,d,q)(P,D,Q)s: adds seasonal AR, differencing and MA terms with period s.

ACF/PACF guide candidate orders but are not proof. Compare rolling-origin performance and residual diagnostics; inspect convergence and forecast intervals.

## ML and deep-learning forecasting

Tree boosting, Random Forest and linear models can use lag features, rolling statistics, calendar variables and exogenous inputs. Build features from strictly past data. Recompute rolling features per fold. RNN/LSTM/GRU, temporal CNNs and transformers can model complex dependencies but require data, careful windows/scaling and strong baselines; complexity does not guarantee accuracy.

## Backtesting / rolling origin

```text
Fold 1: train Jan–Jun -> validate Jul
Fold 2: train Jan–Jul -> validate Aug
Fold 3: train Jan–Aug -> validate Sep
```

Use expanding windows when old data remains useful; sliding windows when old regimes become less relevant. Match horizon, retraining cadence and information availability to production.

## Metrics and uncertainty

MAE/RMSE are scale-dependent. MAPE is unstable near zero. sMAPE has edge cases. MASE scales error against a naive benchmark. WAPE can hide low-volume segment failures. Pinball loss evaluates quantiles. Report by horizon, series and time period. For intervals, check empirical coverage and width; ordinary conformal exchangeability assumptions may fail under temporal dependence/drift.

## Hierarchical forecasting

Forecasts may exist at product, store, region and total levels. Bottom-up, top-down and middle-out methods aggregate differently. Reconciliation makes forecasts coherent. Evaluate granular and aggregate performance.

## Scenarios

**Sudden demand spike:** determine promotion, outage, holiday or data error; include known drivers and monitor regime.

**Many zero-demand periods:** consider intermittent-demand methods such as Croston-family approaches or occurrence-size decomposition.

**New product without history:** use analog products, category priors and attributes; communicate uncertainty.

**Good score for one month only:** backtest across multiple origins/seasons and inspect structural breaks.


---

# 13. Evaluation, Calibration, Explainability and Model Selection

## Classification metrics

For positive class: TP = correctly predicted positive; FP = false positive; FN = missed positive; TN = correctly predicted negative.

- Accuracy = (TP+TN)/all; misleading under imbalance.
- Precision = TP/(TP+FP); reliability of positive alerts.
- Recall = TP/(TP+FN); fraction of positives found.
- Specificity = TN/(TN+FP); fraction of negatives correctly rejected.
- F1 = harmonic mean of precision/recall; F-beta weights recall more for β>1.
- Balanced accuracy = average sensitivity and specificity.
- MCC uses all four confusion-matrix cells.

ROC plots TPR against FPR; ROC-AUC measures ranking. Precision–Recall emphasizes positive retrieval and is often more revealing for rare positives. Report prevalence and threshold-specific metrics. PR-AUC implementations differ; state whether average precision is used.

## Calibration and threshold

A calibrated model's predictions near 0.8 should correspond to about 80% observed positive frequency on a suitable population. Use reliability diagrams, Brier score and log loss. Platt/sigmoid or isotonic calibration needs separate or cross-validated calibration data. Recheck after prevalence/process shifts.

Threshold is a decision policy, not an intrinsic property of the model. Choose by expected cost, capacity, minimum precision/recall or utility on validation data; version and monitor it.

## Regression evaluation

Report MAE, RMSE, R² and business-relevant segment errors. Inspect residual bias, tail error, under/overforecasting and interval coverage. Compare with baseline. Avoid selecting only the metric that makes a model look best.

## Model comparison

Use same splits and target definition. Compare mean and variability across folds, runtime, memory, latency, interpretability, calibration, stability, fairness, maintenance and total cost. Small score improvement may not justify much greater complexity.

## Explainability

- Coefficients: direct for linear models, conditional on specification/scaling.
- Tree rules: inspectable but trees can be unstable.- Permutation importance: metric drop after shuffling; correlated features complicate interpretation.
- Partial dependence: average response while varying feature; may evaluate unrealistic combinations under correlation.
- ICE: individual conditional expectation curves.
- SHAP: attribution relative to background/reference; understand dependence and interaction caveats.

Explanations are not causal effects. Validate stability and subgroup behavior.

## Fairness and subgroup evaluation

Measure quality, calibration and error rates across relevant groups where lawful and appropriate. Fairness definitions can conflict; select based on use case, law and stakeholder input. Investigate coverage, label bias, proxy variables and differential impact. Removing a sensitive column does not remove proxies.


---

# 14. Deploying Machine Learning to Production

## Architecture

```mermaid
flowchart LR
 A[Source systems] --> B[Validated feature pipeline]
 B --> C[Feature store / table]
 C --> D[Batch scorer or model API]
 D --> E[Predictions + model version]
 E --> F[Business application]
 F --> G[Outcome labels]
 G --> H[Monitoring and retraining]
 H --> C
```

Choose batch, online or streaming based on latency, volume and freshness. Batch is simpler/cheaper when decisions can wait; online suits interactive low-latency decisions; streaming supports event-driven use but adds complexity.

## Package preprocessing and model together

Persist the full fitted pipeline, feature names/order, expected types, category behavior, library versions, training data reference, metrics, threshold and model version. Validate compatibility. Only load trusted pickle/joblib artifacts: deserialization can execute code. Store artifacts securely with integrity checks.

```python
import joblib
joblib.dump(model_pipeline, "model_pipeline.joblib")
loaded = joblib.load("model_pipeline.joblib")
predictions = loaded.predict(new_data)
```

## Batch scoring pattern

```python
import pandas as pd
import joblib
pipeline = joblib.load("model_pipeline.joblib")
scoring = pd.read_parquet("daily_scoring_input.parquet")
required = ["age", "tenure_days", "monthly_fee", "contract_type"]
missing = set(required) - set(scoring.columns)
if missing:
    raise ValueError(f"Missing required columns: {sorted(missing)}")
scores = pipeline.predict_proba(scoring[required])[:, 1]
out = scoring[["customer_id"]].copy()
out["churn_probability"] = scores
out["model_version"] = "churn-2026-01"
out.to_parquet("daily_predictions.parquet", index=False)
```

Add idempotency, retries, schema checks, lineage, access control, logging and alerts. Avoid logging unnecessary personal data.

## Online API pattern with FastAPI

```python
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
import joblib, pandas as pd

app = FastAPI(title="Churn Scoring API")
model = joblib.load("model_pipeline.joblib")
class CustomerFeatures(BaseModel):
    age: float | None = Field(default=None, ge=0, le=120)
    tenure_days: int = Field(ge=0)
    monthly_fee: float = Field(ge=0)
    contract_type: str
@app.get("/health")
def health(): return {"status": "ok"}
@app.post("/predict")
def predict(payload: CustomerFeatures):
    try:
        X = pd.DataFrame([payload.model_dump()])
        p = float(model.predict_proba(X)[0, 1])
        return {"churn_probability": p, "model_version": "churn-2026-01"}
    except Exception as exc:
        raise HTTPException(status_code=500, detail="Prediction failed") from exc
```

This is a minimal pattern, not complete security. Add authentication/authorization, rate limits, request limits, timeouts, safe errors, structured logs, pinned dependencies and container hardening.

## Docker pattern

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app/ ./app/
COPY artifacts/model_pipeline.joblib ./artifacts/model_pipeline.joblib
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

Use non-root users, minimal pinned dependencies, vulnerability scanning, runtime secret injection and reproducible builds. Never bake API keys into images.

## CI/CD and release

A release pipeline may run unit tests → data/schema tests → feature tests → training/evaluation → model validation gates → artifact registration → staging → smoke/load tests → approval → canary/blue-green rollout. Keep rollback capability. Separate code deployment from model promotion where possible.

## Monitoring layers

| Layer | Monitor | Example alert |
|---|---|---|
| Service | Availability, latency, throughput, errors | p95 latency exceeds SLO |
| Data | Schema, missingness, range, freshness | Required feature becomes null |
| Feature drift | Distribution changes | PSI / KS exceeds reviewed threshold |
| Prediction | Score distribution and class rate | Positive rate doubles |
| Performance | Precision/recall/MAE after labels arrive | Recall below agreed floor |
| Calibration | Predicted vs observed | Scores overstate risk |
| Fairness | Subgroup quality/impact | Material disparity |
| Business | Retention, fraud loss, cost | Intervention ROI falls |

Drift metrics are signals, not proof of failure. Thresholds need sample-size and business context. True performance monitoring needs trustworthy labels.

## Drift types and retraining

Covariate/data drift: P(X) changes. Label/prior drift: P(Y) changes. Concept drift: P(Y|X) changes. They can occur independently. A feature shift may not hurt model quality; concept drift may occur without obvious marginal feature drift.

Retrain on schedule, monitored triggers or hybrid. Before promotion, compare against champion on time-valid holdout, check subgroup performance/calibration, shadow/canary and approve. Retraining is not automatically beneficial: labels may be delayed/noisy and recent data may be anomalous.

## Production scenarios

**Latency spike:** separate model compute from feature-store/network time; inspect p50/p95/p99, concurrency, payload, cold starts and saturation. Profile; cache/batch where safe; autoscale and define fallback.

**Input schema changes:** validate contract, alert and version transformations; never silently reorder columns or fill arbitrary defaults.

**Offline score better, business outcome worse:** inspect population, threshold, calibration, action policy, delayed labels and intervention effect; rollback if guardrails fail.


---

# 15. Interview Cross-Questions and Scenario Bank

Use **Clarify → Diagnose → Options → Select and justify → Validate → Monitor** for technical scenarios. Use STAR (Situation, Task, Action, Result) for project stories.

## EDA and data quality

1. **A column has 70% missing values.** Do not apply a fixed percentage rule. Investigate mechanism, value, timing, missingness signal, serving availability and model comparison with/without it.
2. **Duplicate rows appear after a join.** Check table grain and key cardinality; aggregate only by a valid business key and assert expected row counts.
3. **Target distribution changes by month.** Check definition, population, seasonality, label delay and business process change; use time-aware evaluation.
4. **A feature has suspiciously strong target relationship.** Verify it exists before prediction time and is not generated by outcome/downstream workflow.
5. **Train/test distributions differ.** Check split logic, time, geography, group identity, source systems and selection bias.

## Missing values and outliers

6. **Mean imputation reduces performance.** Inspect skew/outliers and missingness; compare median, indicator, model-based and native handling inside CV.
7. **Missingness predicts churn.** Validate stability and operational meaning; it may encode collection behavior that later changes.
8. **Outlier is a valid high-value transaction.** Preserve it if in target population; consider robust loss or segment-specific behavior.
9. **IQR flags many records.** Treat as review flags; inspect skew/domain rather than automatically deleting.
10. **New extreme value in production.** Validate schema/range/source and route by risk policy; do not silently clip unless documented.

## Imbalance and classification

11. **Fraud prevalence is 0.1%.** Use natural-prevalence test data, PR-AUC, precision/recall, class-weight/resampling experiments and cost/capacity threshold.
12. **SMOTE improves recall but destroys precision.** Compare cost and alert capacity; tune threshold, sampling ratio, class weights and features.
13. **High ROC-AUC but low precision.** At low prevalence, precision can remain low; inspect PR curve and operating threshold.
14. **Recall is prioritized.** Select threshold meeting recall target; quantify false-positive workload and calibrate if probabilities drive decisions.
15. **Class weights distort probabilities.** Assess calibration on naturally distributed validation data; recalibrate if needed.

## Regression

16. **R² is negative on test.** Model is worse than predicting test mean under R² definition; inspect baseline, shift, features and split.
17. **Residuals fan out.** Possible heteroscedasticity; consider transform, robust SE for inference, justified WLS or alternative loss.
18. **One point dominates OLS.** Check leverage, Cook's distance and source validity; compare robust methods and sensitivity.
19. **Target highly skewed and positive.** Compare original-scale errors, log target with careful back-transform, Gamma/Tweedie or quantile model where assumptions fit.
20. **Underprediction costs more.** Evaluate higher quantile forecast or asymmetric loss and quantify overprediction cost.

## Forecasting

21. **Random split gives excellent score.** Re-evaluate with rolling-origin splits; random split likely leaks future patterns.
22. **Weekly seasonality.** Seasonal-naive baseline, calendar features, decomposition and SARIMA/Holt-Winters candidates; backtest across weeks.
23. **Promotion dates known.** Include promotion/price only if known at forecast origin; evaluate promotion periods separately.
24. **New item has no history.** Use hierarchy/category/analog features and uncertainty; do not pretend item history exists.
25. **Model fails after market event.** Detect structural break, assess regime relevance, retrain/reweight cautiously and widen uncertainty during transition.

## Algorithms and optimization

26. **How does a tree select a split?** For each candidate feature/threshold, compute weighted child impurity and impurity decrease; choose greatest valid decrease subject to constraints.
27. **Why does a tree overfit?** Deep branches isolate small samples/noise; control depth, leaf size, pruning and validate.
28. **Random Forest vs boosting?** Bagging decorrelates/averages trees; boosting adds learners sequentially to optimize loss.
29. **KNN is slow at inference.** Distance to many training points is expensive; reduce features, use neighbor indexes, prototype selection or another model.
30. **SVM poor without scaling.** Distance/margin is scale-sensitive; fit scaler inside CV and tune C/kernel/gamma.
31. **Feature importance ranks ID highest.** Check leakage, cardinality, memorization and split design; arbitrary IDs should not be predictors.
32. **More features improve train but hurt test.** Possible overfit, leakage, unstable selection or shift; regularize and select inside CV.

## Production

33. **Unseen category at inference.** Use explicit unknown-category handling (e.g. one-hot `handle_unknown`), validate category drift and schema.
34. **Training and serving differ.** Compare feature code, defaults, time zones, ordering, library versions, point-in-time joins and missing handling.
35. **Labels arrive after 60 days.** Monitor service/data/prediction indicators immediately and true performance once labels mature; distinguish proxies from outcomes.
36. **Model accuracy drops.** Check data/label pipeline, population, drift, concept change, threshold and evaluation consistency before retraining.
37. **Rollback criteria?** Define service, data-quality, performance and business guardrails; version artifacts and retain stable model.
38. **Why not retrain daily?** Retraining may amplify noise, label delay and anomalies; require evidence and validation gates.

## Project and behavioral questions

39. Describe one model end to end: problem, target, data, baseline, EDA, preprocessing, algorithm choice, validation, metric, deployment and monitoring.
40. Describe a failure: failed assumption, detection, root cause, correction and measurable result.
41. Explain a trade-off: accuracy vs latency, recall vs workload, interpretability vs complexity or freshness vs stability.
42. How did you prevent leakage? Explain split, point-in-time features, pipelines and test protection.
43. How did you communicate? Translate metrics into business impact, uncertainty, limitations and action.

## Concise answer template

> First I would clarify the prediction unit, target definition, time window and business cost. Then I would inspect data quality and split strategy. I would establish a baseline, compare methods that match data and assumptions, and tune with leakage-safe validation. I would select the threshold using business costs/capacity, evaluate on an untouched representative test set, then deploy with schema checks, monitoring and rollback.


---

# 16. Practical Checklists and Glossary

## Before modeling

- [ ] Business question, prediction unit, target, horizon and action defined.
- [ ] Row grain, keys and joins verified.
- [ ] Labels valid and available at correct time.
- [ ] Leakage candidates reviewed.
- [ ] Missingness, duplicates, ranges and category cardinality understood.
- [ ] Time/group structure informs split.
- [ ] Baseline and success metrics agreed.

## During training

- [ ] Preprocessing inside pipeline.
- [ ] Imputation, scaling, encoding and selection fit on training folds only.
- [ ] Resampling only inside training folds.
- [ ] CV matches IID/group/time structure.
- [ ] Hyperparameters and threshold selected without test feedback.
- [ ] Seeds, versions, splits and metrics tracked.

## Evaluation

- [ ] Compare against baseline/current process.
- [ ] Report appropriate metrics and confusion matrix/residual diagnostics.
- [ ] Inspect segments, calibration and uncertainty.
- [ ] Check leakage, drift and test representativeness.
- [ ] Quantify cost, latency and maintainability.
- [ ] Document limitations and intended use.

## Deployment

- [ ] Model and preprocessing artifact versioned together.
- [ ] Input schema, types, units and missing behavior validated.
- [ ] Authentication, authorization, secrets and privacy addressed.
- [ ] Health checks, logs, metrics, alerts and runbooks exist.
- [ ] Staging, canary/shadow, rollback and ownership defined.
- [ ] Data, prediction, performance and business monitoring configured.

## Glossary

| Term | Meaning |
|---|---|
| Feature | Input variable used by model |
| Target / label | Outcome the model learns to predict |
| Leakage | Information unavailable at prediction time influences training/evaluation |
| Imputation | Replacing or modeling missing values |
| Winsorization | Capping values at selected bounds |
| Regularization | Penalizing model complexity/coefficients |
| Hyperparameter | Configuration selected outside direct parameter fitting |
| Cross-validation | Repeated train/validation splits |
| Calibration | Agreement between predicted probabilities and observed frequencies |
| Drift | Change in data, target or input-output relationship over time |
| Backtesting | Historical simulation of forecasting decisions |
| Feature store | Managed system for consistent feature computation/serving |
| Champion/challenger | Current production model and candidate model |
| SLO | Service-level objective for reliability/performance |

## Further references

Use official documentation for version-specific behavior: scikit-learn User Guide (preprocessing, pipelines, model selection, metrics, estimators), imbalanced-learn (resampling pipelines), statsmodels (statistical tests and time series), and FastAPI/Docker docs for deployment. Verify API parameters against installed versions.


---

# 17. Algorithm Mechanics and Mathematical Intuition

This chapter connects the equations to what the training algorithm actually does. The purpose is not to memorize derivations, but to explain why a model updates parameters, selects a split or reduces an objective.

## Gradient descent

Suppose a model has parameters θ and loss J(θ). Gradient descent moves parameters in the direction that most rapidly decreases the local loss:

`θ_new = θ_old − η × ∇J(θ_old)`

where η is the learning rate. A very large learning rate can overshoot or diverge; a very small rate makes training slow. Batch gradient descent uses all training examples per update; stochastic gradient descent uses one; mini-batch uses a subset and is common in practice.

For linear regression with MSE, prediction is `ŷ = Xw + b`. The gradient points toward increasing loss, so subtracting it reduces loss locally. Feature scaling often improves optimization conditioning. Monitor loss curves and validation loss; a falling training loss with rising validation loss can indicate overfitting.

## Linear regression gradient intuition

For n observations, `J(w,b) = (1/(2n)) Σ(ŷᵢ−yᵢ)²`. The factor 1/2 simplifies derivatives. The gradients are proportional to the average residual multiplied by each feature, and the average residual for the intercept. Update weights repeatedly until convergence/stopping. The closed-form OLS solution and iterative gradient descent target the same least-squares objective when correctly implemented, but numerical and computational trade-offs differ.

## Logistic regression loss

For binary label y∈{0,1} and predicted probability p, binary cross-entropy is:

`L = −[y log(p) + (1−y) log(1−p)]`.

A confident wrong prediction receives a large penalty. Logistic regression optimizes probabilities, not just thresholded labels. The threshold is a later decision step. L1/L2 penalties add complexity control to the objective.

## Decision Tree classification: candidate split calculations

At each node:

1. Compute parent impurity from class proportions.
2. Enumerate candidate feature/threshold splits that satisfy constraints.
3. Partition rows into left and right child.
4. Compute each child's impurity.
5. Weight child impurity by child sample fraction.
6. Subtract weighted child impurity from parent impurity.
7. Select the candidate with maximum impurity reduction.
8. Recurse until stopping conditions; optionally prune.

For K classes, Gini is `1−Σpₖ²`; entropy is `−Σpₖlog₂(pₖ)`. If all rows in a node belong to one class, both are zero. If classes are evenly mixed, impurity is high. Sample weights/class weights change effective class proportions and therefore split scores.

### Why the tree chooses a feature

A feature is selected because its best available threshold separates the current node's labels better than other candidates according to the chosen impurity criterion. It is a local, greedy decision. A different sample, criterion, feature encoding or depth constraint can produce a different tree. A split is not a causal discovery.

### Regression tree split selection

For regression, common split criteria reduce target variance or squared error. For a candidate split, calculate the weighted sum of child squared errors around each child's mean. Choose the split with the greatest reduction in squared error (or criterion-specific impurity). Leaves commonly predict the mean target in that leaf; with absolute-error criterion they may predict a median. This creates piecewise-constant predictions and limits extrapolation.

## Bagging and Random Forest math intuition

Averaging multiple noisy, imperfectly correlated estimators can reduce variance. If individual estimator errors have variance σ² and pairwise correlation ρ, the variance of an average of M estimators is approximately `σ²[ρ + (1−ρ)/M]`. Increasing tree diversity (bootstrap samples and random feature subsets) can reduce ρ. If trees are highly correlated, adding more trees gives less variance reduction.

## Boosting intuition

Boosting starts with a simple prediction and adds learners sequentially. Each new learner is trained to improve the current ensemble's loss, often by fitting negative gradients of the loss with respect to current predictions. Learning rate scales each learner's contribution. Too many deep trees can fit noise; shallow trees, shrinkage, subsampling, regularization and early stopping control complexity.

A generic additive model is `F_m(x) = F_(m−1)(x) + η h_m(x)`, where h_m is the next learner and η is learning rate.

## XGBoost concepts

XGBoost optimizes a regularized objective combining training loss and tree complexity. A common conceptual form is `Σ loss(yᵢ, ŷᵢ) + Σ [γT + (λ/2)||w||² + α||w||₁]`, where T is number of leaves and w are leaf scores. It uses first- and second-order gradient information to evaluate splits efficiently.

Important parameters:

| Parameter | Role | Typical trade-off |
|---|---|---|
| `n_estimators` | Number of boosting rounds | More rounds can improve fit or overfit |
| `learning_rate` / `eta` | Shrinks each tree's contribution | Smaller often needs more rounds |
| `max_depth` | Maximum tree depth | Deeper captures interactions but overfits more easily |
| `min_child_weight` | Minimum child Hessian weight | Higher is more conservative |
| `subsample` | Row sampling per tree | Adds randomness; too low can underfit |
| `colsample_bytree` | Feature sampling per tree | Reduces correlation/complexity |
| `gamma` | Minimum loss reduction to split | Higher is more conservative |
| `reg_lambda` | L2 leaf-weight penalty | Shrinks leaf weights |
| `reg_alpha` | L1 leaf-weight penalty | Encourages sparse leaf weights |
| `scale_pos_weight` | Positive-class weight | Useful for imbalance; validate calibration |

Use early stopping on a validation set that respects group/time structure. Exact defaults and supported parameters vary by library version.

## PCA mechanics

PCA centers the feature matrix, computes directions of maximal variance (eigenvectors of covariance matrix or right singular vectors from SVD), then projects data onto the leading components. Components are orthogonal. Scaling is important if features have different units. PCA maximizes variance retained, not target predictiveness.

## Forecasting mechanics: ARIMA in practice

ARIMA(p,d,q) combines autoregressive lags, differencing and moving-average error terms. The AR part uses lagged values; differencing transforms nonstationary series; MA terms model past shocks. Seasonal ARIMA adds seasonal lags/differences at period s. ACF/PACF help generate candidate orders, but rolling-origin validation and residual diagnostics choose among them.

## Optimization and interview follow-ups

**Why does a high learning rate fail?** Updates may jump over a minimum or diverge. Lower it and monitor training/validation curves.

**Why can a tree be unstable?** Greedy split choices are sample-sensitive; small data changes can alter early splits and all descendant branches.

**Why does Random Forest reduce variance?** It averages many less-correlated trees; diversity is as important as tree count.

**Why can boosting overfit with many trees?** The additive ensemble continues fitting residual structure/noise; use learning rate, depth, regularization and early stopping.