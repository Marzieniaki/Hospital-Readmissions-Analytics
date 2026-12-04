# Business Question 4: A1C testing

## Question
Are patients getting their A1C test, and does testing vary by age group or admission type?

## Why it matters
The A1C test measures average blood sugar over about three months. For people with diabetes it is a standard check of how well blood sugar is controlled. If many patients leave hospital without it, follow-up care may be missing a basic check.

## Method
- Query: `sql/04_analysis.sql`, Query 4a (rates) and Query 4b (total check).
- Table: `fact_visits`, joined to `dim_admission_type` for the readable admission label.
- A visit counts as tested when `a1c_result` is not `'None'`. In the dataset, `'None'` means the test was not done. Any other value (`'>7'`, `'>8'`, or `'Norm'`) means it was done.
- Tested rate = tested visits / all visits in the group x 100.

## Checks to run
- Query 4b should return 101,766, the total number of visits.

## Results

Query 4a grid saved as `results/q4a_a1c_tested_by_age_admission.csv` (71 rows).
Checks: the rows add up to 101,766 visits, and 17,018 were tested.

Overall: 16.72% of visits (17,018 of 101,766) had an A1C test.

By age group (all admission types):
- Ages 20-30: 27.0%, the highest of the main groups.
- Ages 30-40: 23.7%.
- Ages 40-50: 22.7%.
- Ages 50-60: 19.6%.
- Ages 60-70: 15.8%.
- Ages 70-80: 13.6%.
- Ages 80-90: 13.0%.
- Ages 90-100: 11.5%, the lowest.

By admission type (all ages):
- Emergency: 19.2% (10,368 of 53,990).
- Urgent: 17.3%.
- Elective: 10.2%.

Testing is highest in younger age groups and lowest in older groups. Elective admissions have the lowest tested rate among the main admission types.
The rates for ages 0-20 and for very small groups are based on few visits, so treat them with caution.

## Follow-up: comparison with more recent data
Counted per patient (first visit, excluding death and hospice; Query 6), the testing rate is 18.36%. That matches the published figure for this database (18.4%). A 2015–2019 US study found 38% of inpatients with diabetes had an A1C during the stay or in the 90 days before. Testing appears higher now but is still far from routine. Full comparison: [`results_a1c_recent.md`](results_a1c_recent.md).

## Limits
- "Tested" means a test was recorded during the visit, not that the result led to a change in treatment.
- Small groups can give unreliable rates. Check the visit count for each row.
- These are associations. The data does not show why testing differs across groups.
