# Medicine change and readmission, adjusted for patient differences

## Question
Q2 found that visits with a diabetes medicine change were readmitted within 30 days more often than visits without one (11.82% vs 10.59%). Is that because of the change itself, or because the patients whose medicines were changed were different in other ways?

## Why it matters
If the gap is real, medicine changes could flag patients who need closer follow-up after discharge. If it is explained by who the patients are, then targeting follow-up on medicine changes alone would add little.

## Method
- Script: `model/medicine_change_adjusted.py`. Outputs: `results/q2_adjusted_medicine_change.csv`, `results/q2_adjusted_by_age.csv`, `results/q2_adjusted_drivers.csv`.
- **Reconciliation first:** on all 101,766 visits the script reproduces Query 2a exactly (47,011 changed with 5,558 readmitted; 54,755 unchanged with 5,799 readmitted) before fitting anything.
- **Visits used:** 99,343 from 69,990 patients. Visits ending in death or hospice (2,423) were removed, because those patients cannot be readmitted. This matches the readmission model.
- **Method:** logistic regression of 30-day readmission (`readmitted = '<30'`) on medicine change (`change = 'Ch'`). The result is an **odds ratio (OR)**: 1.0 means no difference, above 1.0 means changed visits are more likely to be readmitted. Standard errors are clustered by patient, because 46% of visits come from patients with more than one visit.
- **Models:**
  - **A. Unadjusted:** medicine change only.
  - **B. Demographics and admission:** A plus age group, gender, race, admission type, admission source, discharge destination.
  - **C. Fully adjusted:** B plus severity and care measures: prior inpatient, emergency and outpatient visits; days in hospital; lab procedures; procedures; number of medicines; number of diagnoses; primary diagnosis group; A1C result; glucose result; payer; medical specialty; and whether the patient was on any diabetes medicine.
  - **Checks:** A on visits on diabetes medicine only (A1); C on visits on diabetes medicine only (C1); C on each patient's first visit only (C2, so every patient counts once).
- **Adjusted rates** are the average predicted readmission rate if every visit had a change, and if no visit had one, with everything else left as it was.
- Rare categories (fewer than 200 visits; fewer than 1,000 for specialty) were grouped as "Other", and ages under 20 were combined, so every term has enough visits to estimate.

## Results

| Model | Visits | Odds ratio (95% CI) | p-value | Adjusted rate, changed | Adjusted rate, unchanged |
|---|---|---|---|---|---|
| A. Unadjusted | 99,343 | **1.12** (1.08–1.17) | <0.001 | 12.02% | 10.84% |
| A1. Unadjusted, on diabetes medicine only | 76,719 | 1.05 (1.00–1.10) | 0.07 | 12.02% | 11.56% |
| B. Demographics and admission | 99,343 | 1.10 (1.05–1.15) | <0.001 | 11.90% | 10.94% |
| **C. Fully adjusted** | 99,343 | **1.00** (0.96–1.05) | 0.92 | 11.40% | 11.38% |
| C1. Fully adjusted, on diabetes medicine only | 76,719 | 1.00 (0.96–1.05) | 0.90 | 11.85% | 11.82% |
| C2. Fully adjusted, first visit per patient | 69,990 | 0.99 (0.93–1.05) | 0.72 | 8.93% | 9.02% |

**The gap disappears after adjustment.** The unadjusted 1.2-point gap (12.0% vs 10.8%) shrinks to 0.02 points (11.40% vs 11.38%) once patient differences are accounted for. The odds ratio goes from 1.12 to 1.00, and the confidence interval (0.96–1.05) is narrow, so the data rule out anything more than a very small effect in either direction. The two checks (C1, C2) give the same answer.

### What explains the original gap
Each measure was added to model B on its own (`results/q2_adjusted_drivers.csv`):

| Added to model B | Odds ratio for change |
|---|---|
| Nothing (model B) | 1.101 |
| On any diabetes medicine (`diabetesMed`) | **1.017** |
| Number of medicines | 1.057 |
| Days in hospital | 1.085 |
| Prior inpatient visits | 1.086 |
| Each other measure | 1.09–1.11 |

The main reason is the comparison group. A medicine can only be changed for patients who are on diabetes medicine, but the "not changed" group also includes 22,624 visits by patients who were on no diabetes medicine at all. Those patients are readmitted less often. Comparing only patients on diabetes medicine (A1) already shrinks the gap to 0.5 points. Patients whose medicines were changed also had more medicines overall (18.1 vs 14.1 on average) and slightly longer stays (4.7 vs 4.1 days), which explains most of the rest.

### Does it differ by age?
Q2 found the largest gap in ages 20–30. A change × age interaction was added to model C (`results/q2_adjusted_by_age.csv`):

| Age group | Visits | Raw rate, changed | Raw rate, unchanged | Adjusted OR (95% CI) |
|---|---|---|---|---|
| 0–20 | 850 | 5.4% | 4.8% | 0.98 (0.53–1.80) |
| **20–30** | 1,649 | 18.5% | 9.9% | **1.48 (1.05–2.08)** |
| 30–40 | 3,764 | 11.9% | 10.7% | 0.93 (0.75–1.17) |
| 40–50 | 9,607 | 11.5% | 9.8% | 1.08 (0.94–1.25) |
| 50–60 | 17,060 | 10.0% | 9.6% | 0.94 (0.84–1.05) |
| 60–70 | 22,059 | 11.5% | 11.1% | 0.94 (0.86–1.03) |
| 70–80 | 25,331 | 12.4% | 11.8% | 0.96 (0.89–1.05) |
| 80–90 | 16,434 | 14.0% | 11.5% | 1.11 (1.00–1.22) |
| **90–100** | 2,589 | 14.6% | 10.2% | **1.33 (1.04–1.71)** |

The effect does vary by age (interaction test p = 0.010). For ages 20–30 and 90–100, changed visits still have higher odds of readmission after adjustment. Both groups are small and their confidence intervals are wide. With nine age groups tested, a strict correction for multiple comparisons (Bonferroni, p < 0.0056) would not count either as significant. Treat them as leads to check in other data, not as findings.

## Conclusion
The overall link between a medicine change and readmission found in Q2 does not hold once patient differences are taken into account. It comes mainly from comparing patients on diabetes medicine with patients on none, and from changed-medicine patients being more complex. A medicine change on its own is not a useful flag for readmission risk. The only possible exceptions are the youngest (20–30) and oldest (90–100) adults, and those need confirming.

## Limits
- The adjustment uses only what the dataset records. Severity, doses, the reason for the change, and follow-up after discharge are not recorded, so some confounding can remain.
- This is still an observational comparison, not a trial. A result of "no difference" after adjustment means the data show no independent link. It does not prove a change has no effect for any patient.
- "First visit per patient" uses the lowest `encounter_id` as the first visit. The dataset does not give visit dates.
- The data cover 1999–2008.
