# Readmission model: logistic regression

## Purpose
The descriptive questions show which groups have higher readmission rates. This model tests how well the visit characteristics in the dataset, taken together, predict a 30-day readmission for an individual visit. It also shows which characteristics the model relies on most.

## Method
- Script: `model/readmission_model.py`
- Target: readmitted within 30 days (`readmitted = '<30'`), 1 for yes and 0 for no.
- Features: age, time in hospital, lab procedures, procedures, medicines, prior outpatient, emergency, and inpatient visits, number of diagnoses, race, gender, admission type, discharge destination, admission source, A1C result, glucose result, medicine change, diabetes medicine, and insulin.
- Split: 80% training, 20% test, grouped by patient so a patient's visits never appear in both sets. Random seed 42.
- Model: logistic regression with balanced class weights, because only about 11% of visits are readmissions.

## Results (test set, 20,488 visits)

| Measure | Value | What it means |
|---|---|---|
| ROC AUC | 0.669 | 0.5 is random and 1.0 is perfect. 0.67 means the model ranks a readmitted visit above a non-readmitted visit about two-thirds of the time. This is modest. |
| Recall (readmitted) | 0.54 | About half of the actual readmissions were flagged. |
| Precision (readmitted) | 0.19 | About 1 in 5 flagged visits were actual readmissions. |
| Accuracy | 0.67 | Misleading here, because most visits are not readmitted. |

Confusion matrix on the test set (rows = actual, columns = predicted):

|  | Predicted not readmitted | Predicted readmitted |
|---|---|---|
| Actually not readmitted | 12,497 | 5,624 |
| Actually readmitted | 1,084 | 1,283 |

## Most influential features
The full list is in `results/model_top_coefficients.csv`. Discharge destination codes dominate the top of the list.

- **Expired (discharge code 11)** has the largest negative coefficient. Patients who died cannot be readmitted, so this reflects how the outcome is defined rather than a clinical finding.
- **Positive weights (higher readmission odds):** discharge to a Medicare swing bed, a psychiatric hospital, a rehabilitation unit, or another inpatient institution, and the number of prior inpatient visits.
- **Negative weights (lower readmission odds):** discharge to hospice (home or facility) and to a long-term care hospital. These patients are often not discharged to settings where a readmission is likely to be recorded, and this is a pattern in the data, not evidence of a cause.

## Interpretation
- The visit characteristics in this dataset carry some signal about readmission, but not enough for reliable prediction of an individual patient. The model is useful for ranking, not for making decisions about one patient.
- Discharge destination is known at discharge, so the model could support discharge planning. It cannot explain why a readmission happened.
- The model is not adjusted for clinical severity beyond the variables recorded, and it does not show cause.

## Limits
- The dataset has no information on diagnoses beyond three codes, medication doses, or follow-up care after discharge, all of which affect readmission.
- The results come from 1999–2008 data at 130 US hospitals.
- The model was trained once with one split. A cross-validated estimate would give a more stable result.
