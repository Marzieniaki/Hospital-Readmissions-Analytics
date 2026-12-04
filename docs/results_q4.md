# Q4. A1C testing during the hospital stay

## Question
What share of inpatient visits includes an A1C test, and does testing vary by age group or admission type?

## Why it matters
The A1C test measures average blood glucose over roughly three months. Clinical guidelines recommend it for every hospitalised patient with diabetes who has no recent result, because it guides treatment during the stay and at discharge. A low testing rate points to a gap in standard care.

## Method
- **Queries:** `sql/04_analysis.sql`, Query 4a (rates), Query 4b (reconciliation), and Query 6 (per-patient rate, for comparison with published figures).
- **Definition:** a visit counts as tested when `a1c_result <> 'None'`. In the source data, `None` means no test was taken; `>7`, `>8` and `Norm` are results.
- **Output:** `results/q4a_a1c_tested_by_age_admission.csv` (71 groups) and `results/q6_a1c_first_visit.csv`.
- **Validation:** the groups sum to 101,766 visits and 17,018 tested visits.

## Results

**Overall:** 16.72% of visits (17,018 of 101,766) included an A1C test.

**By age group:**

| Age group | Tested |
|---|---|
| 20–30 | **27.0%** |
| 30–40 | 23.7% |
| 40–50 | 22.7% |
| 50–60 | 19.6% |
| 60–70 | 15.8% |
| 70–80 | 13.6% |
| 80–90 | 13.0% |
| 90–100 | **11.5%** |

**By admission type:** emergency 19.2% (10,368 of 53,990), urgent 17.3% and elective 10.2%.

## Interpretation
- Testing falls steadily with age, so the oldest patients, who are also among the most often readmitted, are the least likely to be tested.
- Elective admissions have the lowest testing rate. Patients admitted for planned procedures are less likely to have their diabetes control checked.
- More than four in five visits had no A1C test. That is well short of the guideline.

## Follow-up: comparison with published and more recent data
Query 6 calculates the rate per patient: first visit only, excluding death and hospice. That is how the original published study of this dataset defined it. The result is 18.36%, which matches the published 18.4% and confirms the testing definition used here. A 2015–2019 study of five US hospitals found 38% of inpatients with diabetes had an A1C, but under a wider definition. Testing appears to have risen but is still far from routine. Full comparison: [results_a1c_recent.md](results_a1c_recent.md).

## Caveats
- "Tested" means a result was recorded during the visit. Tests taken shortly before admission are not captured, so the true share of patients with a recent A1C is higher.
- Rates for the under-20 age groups and small admission types rest on few visits.
- These are descriptive associations, and the data does not record why testing differs.
