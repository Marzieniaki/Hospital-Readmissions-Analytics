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
Pending. The grid will be added here after the query is run.

## Limits
- "Tested" means a test was recorded during the visit, not that the result led to a change in treatment.
- Small groups can give unreliable rates. Check the visit count for each row.
- These are associations. The data does not show why testing differs across groups.
