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
Pending. The grid will be added here after the query is run.

## Limits
- Averages can be pulled up by a few very long stays or very high counts. Read them alongside the visit count for each row.
- Small groups can give unreliable averages. Treat rows with very few visits with caution.
- These are associations. The data doesn't show why stays or treatment differ across groups.
