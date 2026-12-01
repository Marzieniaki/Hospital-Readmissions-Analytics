# Business Question 1: 30-day readmission rate by age group and admission type

## Question
What share of hospital visits for diabetic patients ended in a readmission within 30 days, for each age group and admission type?

## Why it matters
Readmission within 30 days is a common measure of care quality. Frequent early returns can point to discharges that were too early or to gaps in follow-up care. Knowing which groups have the highest rates shows where follow-up support would have the most effect.

## Method
- Query: `sql/04_analysis.sql` (Query 1a).
- Table: `fact_visits`, one row per visit, joined to `dim_admission_type` for the readable admission type label.
- A visit counts as readmitted when `readmitted = '<30'`. Visits with `>30` or `NO` do not count.
- Rate = readmitted visits / all visits in the group x 100, rounded to two decimals.
- Output saved as `results/q1_readmission_by_age_admission.csv`.

## Checks
- Visits across all 71 rows sum to 101,766, which matches the cleaned dataset (Query 1b).
- Readmitted visits sum to 11,357, an overall rate of 11.16%.

## Findings
- **Overall:** 11.16% of visits (11,357 of 101,766) ended in a readmission within 30 days.
- **By age (all admission types combined):**
  - Ages 20-30: about 14.2% (236 of 1,657), the highest of the main age groups.
  - Ages 80-90: about 12.1%.
  - Ages 70-80: about 11.8%.
  - Ages 90-100: about 11.1%.
  - Ages 50-60: about 9.7%, the lowest of the main age groups.
- **By admission type:** Emergency and Urgent admissions have higher rates than Elective admissions in most age groups. For ages 20-30, Emergency is about 15.4% and Urgent about 17.1%, compared with about 7.7% for Elective.

## Limits
- These are associations. The data does not show why rates differ.
- Some groups are very small (for example Newborn, Trauma Center, Not Mapped, and some 0-10 and 10-20 groups). A rate such as 100% or 0% in those rows comes from one or two visits and should not be interpreted.
- "Not Available" and "Unknown" admission types are kept as their own groups, not removed.
