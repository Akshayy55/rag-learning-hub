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
