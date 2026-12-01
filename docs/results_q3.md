# Business Question 3: Length of stay, labs, and medicines

## Question
How long do patients stay, and how many lab procedures and medicines do they receive, by admission type and discharge destination?

## Why it matters
Longer stays and more tests and medicines usually mean more resources are used. Comparing these across admission and discharge types shows where care is most intensive, and where discharge planning or follow-up may need more attention.

## Method
- Query: `sql/04_analysis.sql`, Query 3a (averages) and Query 3b (total check).
- Tables: `fact_visits` joined to `dim_admission_type` and `dim_discharge` for the readable labels.
- Measures: `time_in_hospital` (days), `num_lab_procedures`, and `num_medications`, each averaged per group and rounded to two decimals.
- Each row is one admission type paired with one discharge destination.

## Checks to run
- Query 3b should return 101,766, the total number of visits.

## Results

Query 3a grid saved as `results/q3a_stay_labs_meds_by_admission_discharge.csv` (117 rows).
Query 3b returned 101,766, matching the total visits.

Overall averages across all visits (weighted by visits):
- Days in hospital: 4.40
- Lab procedures: 43.10
- Medicines: 16.02

By discharge destination (largest groups, weighted averages):

| Discharge destination | Visits | Avg days | Avg labs | Avg medicines |
|---|---|---|---|---|
| Discharged to home | 60,234 | 3.70 | 41.98 | 14.80 |
| Discharged/transferred to SNF | 13,954 | 5.78 | 45.52 | 17.96 |
| Discharged/transferred to home with home health service | 12,902 | 5.44 | 43.97 | 18.77 |
| Unknown | 3,691 | 5.24 | 43.04 | 16.20 |

By admission type (weighted averages):
- Emergency: 4.38 days across 53,990 visits.
- Elective: 4.32 days across 18,869 visits.
- Urgent: 4.61 days across 18,480 visits.

Patients discharged to a skilled nursing facility (SNF) or with home health service stayed about 1.5 to 2 days longer on average than patients discharged to home, and received more medicines.
The differences between admission types are small.

Some rows contain very few visits (for example, Trauma Center or Newborn), so their averages are not reliable.

## Limits
- Averages can be pulled up by a few very long stays or very high counts. Read them alongside the visit count for each row.
- Small groups can give unreliable averages. Treat rows with very few visits with caution.
- These are associations. The data doesn't show why stays or treatment differ across groups.
