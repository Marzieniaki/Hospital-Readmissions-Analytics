# Readmission model: predicting 30-day readmission

## Purpose
The descriptive questions show which groups have higher readmission rates. This model tests how well the visit data can predict whether an individual visit is followed by a readmission within 30 days, which features drive the prediction, and whether a small set of features is enough.

## Method
- Script: `model/readmission_model.py`. Outputs: `results/model_comparison.csv`, `results/model_feature_importance.csv`.
- **Target:** `readmitted = '<30'` (1) vs. all other visits (0). 11.39% of the visits used are readmissions.
- **Visits used:** 99,343. The 2,423 visits that ended in death or hospice were excluded, because those patients cannot be readmitted (43 of them are marked as readmitted).
- **Features (44):** 9 numeric (days in hospital, lab procedures, procedures, medicines, prior outpatient, emergency, and inpatient visits, number of diagnoses, age) and 35 categorical (race, gender, admission type, discharge destination, admission source, payer, medical specialty, A1C and glucose results, medicine change, diabetes medicine, 21 individual medicines, and the first three diagnosis codes grouped into broad ICD-9 categories). Patient and encounter IDs, weight (97% missing), and two medicine columns that never vary were left out.
- **Held-out test set:** 20% of patients (19,821 visits), split by patient so no patient appears in both training and test data. It was not used for model choice or feature selection.
- **Cross-validation:** 5-fold on the other 80% (79,522 visits), stratified and split by patient.
- **Models compared:** logistic regression, random forest, and gradient boosting (HistGradientBoosting), all with class weights because readmissions are only about 1 in 9 visits.
- **Feature importance:** permutation importance. Each feature is shuffled on the validation folds, and the drop in ROC AUC measures how much the model relied on it.

## Results

### Why accuracy is not the main measure
A model that always predicts "not readmitted" is 88.6% accurate and finds no readmissions. The balanced models score 65–68% accuracy because they flag many more visits as risky. ROC AUC, recall, and precision describe the model better. ROC AUC is 0.5 for guessing and 1.0 for perfect ranking.

### Comparison table

| Model | Features | CV AUC (mean ± SD) | CV recall | CV precision | CV accuracy | Test AUC | Test recall | Test precision | Test accuracy |
|---|---|---|---|---|---|---|---|---|---|
| Always predict "no" | 0 | 0.500 | 0 | n/a | 0.886 | n/a | n/a | n/a | n/a |
| Logistic regression | 44 | 0.665 ± 0.005 | 0.552 | 0.186 | 0.671 | 0.659 | 0.528 | 0.176 | 0.672 |
| Random forest | 44 | 0.670 ± 0.006 | 0.547 | 0.188 | 0.678 | 0.665 | 0.544 | 0.181 | 0.674 |
| **Gradient boosting** | 44 | **0.671 ± 0.006** | 0.581 | 0.182 | 0.652 | 0.666 | 0.572 | 0.179 | 0.660 |
| Gradient boosting, top 5 features | 5 | 0.665 ± 0.007 | 0.572 | 0.183 | 0.658 | 0.658 | 0.554 | 0.175 | 0.660 |
| Gradient boosting, top 4 features | 4 | 0.663 ± 0.007 | 0.580 | 0.178 | 0.645 | 0.656 | 0.560 | 0.173 | 0.652 |
| Gradient boosting, top 3 features | 3 | 0.660 ± 0.007 | 0.619 | 0.173 | 0.616 | 0.654 | 0.614 | 0.162 | 0.604 |

All metrics use a 0.5 probability cutoff. "CV" means the mean across the 5 patient-grouped folds; "Test" means the held-out test set.

### Most important features
From `results/model_feature_importance.csv` (drop in AUC when the feature is shuffled):

| Rank | Feature | AUC drop |
|---|---|---|
| 1 | Number of prior inpatient visits (`number_inpatient`) | 0.082 |
| 2 | Discharge destination (`discharge_disposition_id`) | 0.044 |
| 3 | Primary diagnosis group (`diag_1_group`) | 0.004 |
| 4 | Payer (`payer_code`) | 0.004 |
| 5 | Prior emergency visits (`number_emergency`) | 0.003 |

Prior inpatient visits and discharge destination are far ahead of everything else. Each remaining feature adds very little on its own.

## Interpretation
- All three algorithms reach a cross-validated AUC of about 0.67. The ranking from the three algorithms is nearly the same, so the limit is the information in the data, not the choice of algorithm.
- The model ranks a readmitted visit above a non-readmitted visit about two-thirds of the time. It catches about 55–58% of readmissions, but only about 18% of the visits it flags are real readmissions. It is useful for prioritising follow-up, not for predicting what will happen to one patient.
- Five features give nearly the same result as all 44: cross-validated AUC 0.665 versus 0.671, and test AUC 0.658 versus 0.666. The gap is about one standard deviation across folds. Three features still reach 0.660.
- Prior inpatient visits are the strongest signal. Patients with a history of hospital stays are more likely to return.

## Limits
- The dataset has no information about severity, medication doses, follow-up care after discharge, or social factors, all of which affect readmission. This probably explains the ceiling near 0.67.
- Diagnoses were grouped into broad categories, so detail within a category is lost.
- Features were chosen and models were compared using only the development data, but the test set is a single split, so its numbers carry some random variation. The fold-to-fold standard deviation (about 0.006) gives a sense of the size.
- Importance shows what the model relies on, not what causes readmission. Features that are correlated can share importance.
- The data covers 1999–2008 at 130 US hospitals.
