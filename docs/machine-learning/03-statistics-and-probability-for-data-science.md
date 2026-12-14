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
