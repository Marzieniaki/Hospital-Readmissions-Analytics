# Q3. Length of stay, lab tests and medicines by admission type and discharge destination

## Question
How long do patients stay, and how many lab procedures and medicines do they receive, by admission type and discharge destination?

## Why it matters
Length of stay and the volume of tests and medicines are the main drivers of inpatient cost. Comparing them across admission and discharge pathways shows where care is most intensive, and where discharge planning has the most at stake.

## Method
- **Queries:** `sql/04_analysis.sql`, Query 3a (averages) and Query 3b (reconciliation).
- **Data:** `fact_visits` joined to `dim_admission_type` and `dim_discharge`.
- **Measures:** average `time_in_hospital` (days), `num_lab_procedures` and `num_medications` for each admission type × discharge destination.
- **Output:** `results/q3a_stay_labs_meds_by_admission_discharge.csv`, 117 combinations.
- **Validation:** the combinations sum to 101,766 visits. The figures below are weighted by visit count.

## Results

**Overall:** 4.40 days in hospital, 43.1 lab procedures and 16.0 medicines per visit.

**By discharge destination** (four largest groups):

| Discharge destination | Visits | Avg days | Avg lab procedures | Avg medicines |
|---|---|---|---|---|
| Home | 60,234 | 3.70 | 42.0 | 14.8 |
| Skilled nursing facility | 13,954 | **5.78** | 45.5 | 18.0 |
| Home with home health service | 12,902 | 5.44 | 44.0 | **18.8** |
| Unknown | 3,691 | 5.24 | 43.0 | 16.2 |

**By admission type:** emergency 4.38 days (53,990 visits), elective 4.32 days (18,869) and urgent 4.61 days (18,480).

## Interpretation
- Discharge destination is linked to resource use much more than admission type. Patients who leave for a skilled nursing facility, or go home with home health support, stay 1.7–2.1 days longer than those discharged home, and receive about 3–4 more medicines.
- Patients who need continued care after discharge are therefore the most resource-intensive group during the stay as well. Discharge planning for them could start early in the admission.
- Admission type makes little difference to length of stay (4.3–4.6 days).

## Caveats
- Averages can be raised by a small number of very long stays. Read them alongside the visit counts.
- Combinations with few visits (for example trauma centre, newborn) give unstable averages.
- These are descriptive associations, and the data does not record why stays differ.
