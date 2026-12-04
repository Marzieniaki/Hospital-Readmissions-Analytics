# Executive summary: 30-day readmissions in diabetic inpatient care

## Objective
Identify which patients are most often readmitted within 30 days, whether common care factors (medicine changes, A1C testing, length of stay) are linked to readmission, and how well readmission can be predicted from routinely recorded data.

## Data
- 101,766 inpatient visits by 71,518 patients with diabetes, at 130 US hospitals, 1999–2008.
- Source: UCI Machine Learning Repository, licensed under CC BY 4.0.
- Outcome: readmission within 30 days of discharge, recorded for 11,357 visits (11.16%).

## Approach
1. Profiled and documented all 50 source columns.
2. Cleaned the data. Missing values were labelled, not dropped, and codes were mapped to readable labels.
3. Modelled the data as a SQLite star schema.
4. Answered four business questions in SQL, each reconciled to the dataset totals.
5. Tested the main association with adjusted logistic regression.
6. Built and validated a readmission prediction model.
7. Compared the A1C testing rate with published and more recent data.
8. Delivered an interactive dashboard and automated checks of every result.

## Findings

| Area | Finding |
|---|---|
| Readmission rate | 11.16% overall. Highest at ages 20–30 (14.2%); lowest among adults at ages 50–60 (9.7%). Emergency (11.5%) and urgent (11.2%) admissions are above elective (10.4%). |
| Medicine change | Unadjusted: 11.82% readmitted with a change vs 10.59% without. Fully adjusted: **no difference** (OR 1.00, 95% CI 0.96–1.05). Two sensitivity analyses agree. |
| Why the raw gap appeared | The "no change" group includes 22,624 visits by patients on no diabetes medicine, who are readmitted less often. Changed-medicine patients were also more complex: 18.1 vs 14.1 medicines, and 4.7 vs 4.1 days in hospital. |
| Length of stay | 4.4 days on average. 3.7 days when discharged home; 5.8 days when transferred to a skilled nursing facility. Among the largest discharge groups, patients sent home with home health services received the most medicines (18.8 on average). |
| A1C testing | 16.7% of visits (18.4% per patient, matching the published figure). Falls with age, from 27.0% at ages 20–30 to 11.5% at ages 90–100. A 2015–2019 US study reports 38% under a wider definition: testing has risen but is still far from routine. |
| Prediction | Gradient boosting reaches a cross-validated ROC AUC of 0.671 (0.666 on held-out patients). It catches about 57% of readmissions at 18% precision. Prior inpatient admissions and discharge destination dominate; five features come within 0.006 cross-validated AUC of the full 44-feature model. |

## Implications
- **Use history, not single care events, to target follow-up.** Prior inpatient admissions and discharge destination identify higher-risk patients better than any in-hospital event.
- **Do not use a medicine change alone as a risk flag.** Its raw link to readmission is explained by who receives the change. Ages 20–30 and 90–100 are possible exceptions and should be confirmed in other data.
- **A1C testing is an opportunity.** Most inpatients with diabetes were not tested, especially older patients. Raising testing towards the guideline is a low-cost, measurable improvement.
- **A simple risk model is viable.** A five-feature model performs almost as well as the full model. It is suited to ranking patients for follow-up, not to predicting individual outcomes.

## Limitations
- The data is observational. Adjustment covers recorded variables only, not severity, doses, treatment reasons or post-discharge care.
- The data covers 1999–2008 and has no visit dates. The A1C trend relies on a published study with a wider definition.
- Rates for small groups (fewer than about 100 visits) are not reliable.

## Next steps
- Confirm the age-specific medicine-change effects (ages 20–30 and 90–100) in an independent dataset.
- Measure the A1C testing trend year by year in a dated dataset such as MIMIC-IV (2008–2019, credentialed access).
- Add post-discharge and social factors, if available, to lift prediction above the current ceiling of about 0.67 AUC.
