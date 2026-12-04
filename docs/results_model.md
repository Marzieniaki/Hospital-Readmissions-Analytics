# Readmission prediction model

## Objective
Measure how well routinely recorded visit data can predict a readmission within 30 days, find which features drive the prediction, and test whether a small feature set is enough for a practical risk score.

## Method
- **Script:** `model/readmission_model.py`. Outputs: `results/model_comparison.csv` and `results/model_feature_importance.csv`.
- **Target:** readmission within 30 days (`readmitted = '<30'`). This is the positive class in 11.39% of the visits used.
- **Visits used:** 99,343. The 2,423 visits that ended in death or hospice are excluded, because readmission is not possible for them.
- **Features (44):**
  - 9 numeric: length of stay, lab procedures, procedures, medicines, prior outpatient, emergency and inpatient visits, number of diagnoses, age.
  - 35 categorical: demographics, admission type and source, discharge destination, payer, specialty, A1C and glucose results, medicine change and use, 21 individual medicines, and the three diagnosis codes grouped into ICD-9 chapters.
  - Excluded: identifiers, weight (97% missing) and two medicine columns with no variation.
- **Validation design:**
  - **Held-out test set:** 20% of patients (19,821 visits), split by patient. It was never used for model selection or feature selection.
  - **Cross-validation:** 5-fold, stratified and grouped by patient, on the remaining 79,522 visits. No patient appears in both a training and a validation fold.
- **Models:** logistic regression, random forest and histogram gradient boosting, all class-weighted to handle the 1-in-9 class imbalance.
- **Feature importance:** permutation importance on the validation folds, measured as the drop in ROC AUC when a feature is shuffled.
- **Reduced models:** gradient boosting retrained on the top 3, 4 and 5 features.

## Why ROC AUC, not accuracy
A model that always predicts "no readmission" is 88.6% accurate but finds no readmissions. ROC AUC measures how well the model ranks readmitted visits above the others, regardless of where the cutoff is set: 0.5 is chance and 1.0 is perfect. Recall and precision show the trade-off at the 0.5 cutoff.

## Results

| Model | Features | CV AUC (mean ± SD) | CV recall | CV precision | Test AUC | Test recall | Test precision |
|---|---|---|---|---|---|---|---|
| Baseline: always "no" | 0 | 0.500 | 0 | — | — | — | — |
| Logistic regression | 44 | 0.665 ± 0.005 | 0.552 | 0.186 | 0.659 | 0.528 | 0.176 |
| Random forest | 44 | 0.670 ± 0.006 | 0.547 | 0.188 | 0.665 | 0.544 | 0.181 |
| **Gradient boosting** | 44 | **0.671 ± 0.006** | 0.581 | 0.182 | **0.666** | 0.572 | 0.179 |
| Gradient boosting | 5 | 0.665 ± 0.007 | 0.572 | 0.183 | 0.658 | 0.554 | 0.175 |
| Gradient boosting | 4 | 0.663 ± 0.007 | 0.580 | 0.178 | 0.656 | 0.560 | 0.173 |
| Gradient boosting | 3 | 0.660 ± 0.007 | 0.619 | 0.173 | 0.654 | 0.614 | 0.162 |

Accuracy for every model is in `results/model_comparison.csv`.

### Feature importance (gradient boosting)

| Rank | Feature | Drop in AUC when shuffled |
|---|---|---|
| 1 | Prior inpatient visits (`number_inpatient`) | 0.082 |
| 2 | Discharge destination | 0.044 |
| 3 | Primary diagnosis group | 0.004 |
| 4 | Payer | 0.004 |
| 5 | Prior emergency visits | 0.003 |

## Interpretation
- **The limit is in the data, not the algorithm.** Three very different models converge on an AUC of about 0.67. The information that would separate the classes is simply not recorded.
- **Two features carry most of the signal.** Prior inpatient admissions and discharge destination are well ahead of every other feature.
- **A five-feature model is nearly as good.** It loses 0.006 in cross-validated AUC, about one fold-to-fold standard deviation, and is far simpler to deploy and explain.
- **Use it for prioritisation, not for individual decisions.** The model ranks a readmitted visit above a non-readmitted one about two-thirds of the time. At the 0.5 cutoff it catches about 57% of readmissions, but only about 18% of flagged visits are true readmissions.

## Limitations
- Severity, medication doses, post-discharge follow-up and social factors are not recorded. They are known drivers of readmission and likely explain the AUC ceiling.
- Diagnoses are grouped into broad chapters, which loses detail within each chapter.
- The test set is a single split. The cross-validation standard deviation (about 0.006) indicates the size of the sampling noise.
- Permutation importance shows what the model relies on, not what causes readmission. Correlated features can share importance.
- **Reproducibility:** a re-run with scikit-learn 1.9.1 reproduced every AUC and the feature ranking exactly. Some recall and precision values differed in the third decimal place, which is expected across library versions.
