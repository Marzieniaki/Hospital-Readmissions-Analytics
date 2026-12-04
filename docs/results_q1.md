# Q1. 30-day readmission rate by age group and admission type

## Question
What share of inpatient visits is followed by a readmission within 30 days, and how does this vary by age group and admission type?

## Why it matters
Thirty-day readmission is a standard measure of hospital care quality. Frequent early returns can signal premature discharge or gaps in follow-up care. Knowing which groups return most often shows where post-discharge support would have the greatest effect.

## Method
- **Queries:** `sql/04_analysis.sql`, Query 1a (rates) and Query 1b (reconciliation). Query 5 ranks age groups within each admission type.
- **Data:** `fact_visits` joined to `dim_admission_type`.
- **Definition:** a visit is readmitted when `readmitted = '<30'`. The rate is readmitted visits ÷ all visits in the group.
- **Output:** `results/q1_readmission_by_age_admission.csv`, 71 age group × admission type combinations.
- **Validation:** the groups sum to 101,766 visits and 11,357 readmissions.

## Results

**Overall:** 11.16% of visits (11,357 of 101,766) were followed by a readmission within 30 days.

**By age group** (all admission types):

| Age group | Readmission rate |
|---|---|
| 20–30 | **14.2%** (236 of 1,657), the highest |
| 80–90 | 12.1% |
| 70–80 | 11.8% |
| 90–100 | 11.1% |
| 50–60 | 9.7%, the lowest among adults |

**By admission type:** emergency (11.5%) and urgent (11.2%) admissions have higher rates than elective admissions (10.4%), and the same pattern holds in most age groups. The gap is widest at ages 20–30: 15.4% for emergency and 17.1% for urgent, against 7.7% for elective.

### Highest-risk age groups within each admission type (window functions)
Query 5 calculates rates for each group in a CTE and adds each admission type's overall rate with `SUM() OVER (PARTITION BY …)`. It then ranks age groups with `RANK() OVER (PARTITION BY … ORDER BY …)`. Only groups with at least 200 visits are ranked.

| Admission type | Rank | Age group | Visits | Rate | Type overall | Difference (points) |
|---|---|---|---|---|---|---|
| Emergency | 1 | 20–30 | 941 | 15.41% | 11.52% | +3.89 |
| Emergency | 2 | 70–80 | 13,474 | 12.42% | 11.52% | +0.90 |
| Emergency | 3 | 80–90 | 9,878 | 12.24% | 11.52% | +0.72 |
| Urgent | 1 | 20–30 | 286 | 17.13% | 11.18% | +5.95 |
| Urgent | 2 | 90–100 | 477 | 14.05% | 11.18% | +2.87 |
| Urgent | 3 | 70–80 | 4,639 | 11.64% | 11.18% | +0.46 |
| Elective | 1 | 80–90 | 2,367 | 13.18% | 10.39% | +2.79 |
| Elective | 2 | 70–80 | 5,067 | 10.64% | 10.39% | +0.25 |
| Elective | 3 | 90–100 | 245 | 10.20% | 10.39% | −0.19 |

Rows for the "Unknown" and "Not Available" admission types are in the query output but not shown here.

## Interpretation
- Young adults (20–30) admitted as emergency or urgent cases are the clearest high-risk group. Their rates are 4–6 points above their admission type's average, though both groups are small (941 and 286 visits).
- Among elective admissions, the oldest patients (80–90) are most at risk.
- Readmission risk does not rise steadily with age: it peaks at ages 20–30, dips at 50–60 and rises again after 70.

## Caveats
- These are descriptive associations. The query does not explain why rates differ.
- Very small groups (newborn, trauma centre, some under-20 groups) can show rates of 0% or 100% from one or two visits, and should not be interpreted.
- "Unknown" and "Not Available" admission types are kept as their own groups, so every visit is counted.
