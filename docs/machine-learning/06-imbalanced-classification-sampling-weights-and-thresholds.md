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
