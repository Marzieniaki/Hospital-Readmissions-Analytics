# Q2 follow-up: medicine change and readmission, adjusted for patient differences

## Summary
Unadjusted, visits with a diabetes medicine change are readmitted more often (odds ratio 1.12). After adjusting for demographics, admission details and severity, **the association disappears: OR 1.00, 95% CI 0.96–1.05.** The raw gap comes mainly from the comparison group, which includes patients on no diabetes medicine. A medicine change on its own is not a useful readmission risk flag.

## Question
Q2 found a 1.2-point higher readmission rate for visits with a medicine change (11.82% vs 10.59%). Is that an effect of the change, or a difference between the patients who receive one and those who do not?

## Method
- **Script:** `model/medicine_change_adjusted.py`. Outputs: `results/q2_adjusted_medicine_change.csv`, `results/q2_adjusted_by_age.csv` and `results/q2_adjusted_drivers.csv`.
- **Reconciliation:** before modelling, the script reproduces the Query 2a counts on all 101,766 visits, and stops if they do not match.
- **Population:** 99,343 visits from 69,990 patients. The 2,423 visits that ended in death or hospice are excluded, because readmission is not possible for them. This matches the prediction model.
- **Model:** logistic regression of 30-day readmission on medicine change, reported as an odds ratio (OR). Standard errors are clustered by patient, because 46% of visits belong to patients with more than one visit.
- **Adjustment sets:**
  - **A. Unadjusted.**
  - **B. Demographics and admission:** age group, gender, race, admission type, admission source, discharge destination.
  - **C. Fully adjusted:** B plus severity and care measures:
    - prior inpatient, emergency and outpatient visits
    - length of stay, lab procedures, procedures, number of medicines, number of diagnoses
    - primary diagnosis group, A1C and glucose results
    - payer, medical specialty, and diabetes medicine use
- **Sensitivity analyses:**
  - **C1:** model C restricted to patients on diabetes medicine.
  - **C2:** model C on each patient's first visit only, so the observations are independent.
- **Adjusted rates:** the average predicted rate with every visit set to "changed", and then to "not changed", holding all other variables at their observed values.
- **Sparse categories:** categories with fewer than 200 visits (fewer than 1,000 for specialty) are grouped as "Other", and ages under 20 are combined, so every estimate is stable.

## Results

| Model | Visits | OR (95% CI) | p | Adjusted rate, changed | Adjusted rate, not changed |
|---|---|---|---|---|---|
| A. Unadjusted | 99,343 | **1.12** (1.08–1.17) | <0.001 | 12.02% | 10.84% |
| A1. Unadjusted, on diabetes medicine only | 76,719 | 1.05 (1.00–1.10) | 0.07 | 12.02% | 11.56% |
| B. Demographics and admission | 99,343 | 1.10 (1.05–1.15) | <0.001 | 11.90% | 10.94% |
| **C. Fully adjusted** | 99,343 | **1.00** (0.96–1.05) | 0.92 | 11.40% | 11.38% |
| C1. Fully adjusted, on diabetes medicine only | 76,719 | 1.00 (0.96–1.05) | 0.90 | 11.85% | 11.82% |
| C2. Fully adjusted, first visit per patient | 69,990 | 0.99 (0.93–1.05) | 0.72 | 8.93% | 9.02% |

The 1.2-point raw gap shrinks to 0.02 points after full adjustment. The confidence interval is narrow, so anything beyond a very small effect in either direction can be ruled out. Both sensitivity analyses agree.

### What explains the raw gap
Each severity or care measure was added to model B on its own (`results/q2_adjusted_drivers.csv`):

| Added to model B | OR for medicine change |
|---|---|
| None (model B) | 1.101 |
| Diabetes medicine use | **1.017** |
| Number of medicines | 1.057 |
| Length of stay | 1.085 |
| Prior inpatient visits | 1.086 |
| Each remaining measure | 1.09–1.11 |

- **Main driver: the comparison group.** A medicine change can only happen to a patient on diabetes medicine. The "not changed" group, however, also includes 22,624 visits by patients on no diabetes medicine, and they are readmitted less often. Restricting to patients on medicine (A1) alone cuts the raw gap to 0.5 points.
- **Remaining difference: case complexity.** Changed-medicine visits involve more medicines (18.1 vs 14.1 on average) and longer stays (4.7 vs 4.1 days).

### Variation by age
Q2 showed the widest raw gap at ages 20–30. A change × age interaction was added to model C (`results/q2_adjusted_by_age.csv`):

| Age group | Visits | Raw rate, changed | Raw rate, not changed | Adjusted OR (95% CI) |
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

The association varies by age (joint interaction test p = 0.010). Ages 20–30 and 90–100 keep higher adjusted odds. However, both groups are small, their intervals are wide, and neither survives a Bonferroni correction for nine comparisons (p < 0.0056). They are hypotheses to test in independent data, not findings.

## Conclusion
Once patient differences are accounted for, medicine change has no independent association with 30-day readmission. Follow-up resources are better targeted using prior admissions and discharge destination (see the [prediction model](results_model.md)). The youngest and oldest adults are possible exceptions that need confirming.

## Limitations
- Adjustment covers recorded variables only. Severity, doses, the reason for the change and post-discharge follow-up are not recorded, so residual confounding is possible.
- This is an observational analysis, not a trial. "No independent association" does not mean a change could have no effect for any individual patient.
- The first visit is taken as the lowest `encounter_id`, because the data has no visit dates.
- The data covers 1999–2008.
