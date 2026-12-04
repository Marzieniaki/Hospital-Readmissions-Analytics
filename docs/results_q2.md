# Q2. Diabetes medicine change and 30-day readmission

## Question
Are visits in which the patient's diabetes medicine was changed readmitted within 30 days at a different rate from visits without a change?

## Why it matters
A medicine change could mark patients whose condition is unstable, who then need closer follow-up. If changes are linked to readmission, they could be used as a simple flag at discharge. If they are not, follow-up resources are better targeted elsewhere.

## Method
- **Queries:** `sql/04_analysis.sql`, Query 2a (overall) and Query 2b (by age group and admission type).
- **Definitions:** a medicine change is `change_flag = 'Ch'`, and a readmission is `readmitted = '<30'`. Rates are calculated separately for changed and unchanged visits in each group.
- **Robustness:** `NULLIF` guards the division, so a group with no changed (or no unchanged) visits returns an empty value instead of an error.
- **Output:** `results/q2b_change_by_age_admission.csv`, 71 groups.
- **Validation:** 47,011 changed + 54,755 unchanged = 101,766 visits, and 5,558 + 5,799 = 11,357 readmissions. The 71 rows of Query 2b sum to the same totals.

## Results

| Medicine change | Visits | Readmitted within 30 days | Rate |
|---|---|---|---|
| Changed | 47,011 | 5,558 | **11.82%** |
| Not changed | 54,755 | 5,799 | **10.59%** |

- Medicine was changed in 46% of visits.
- Changed visits had a rate about 1.2 points higher.
- **Consistency across groups:** in 20 of the 24 groups with at least 200 visits, the changed rate is higher. The four exceptions (ages 30–40 emergency, 50–60 urgent, 60–70 emergency, 70–80 urgent) differ by less than 1.5 points.
- **Where the gap is widest:** ages 20–30. For urgent admissions the rates are 24.8% vs 11.5%; for elective admissions, 13.3% vs 3.1%.

## Follow-up: the gap does not survive adjustment
This query compares raw rates, and the two groups differ in important ways. The [adjusted analysis](results_adjusted.md) uses logistic regression to control for demographics, admission details and severity measures. **The odds ratio falls from 1.12 to 1.00 (95% CI 0.96–1.05), meaning no independent association.**

Most of the raw gap comes from the comparison group. Only patients on diabetes medicine can have a change, but the "not changed" group also includes patients on no diabetes medicine, who are readmitted less often.

## Caveats
- This query is an unadjusted comparison. The adjusted analysis supersedes it as evidence about the effect of a medicine change.
- Small groups (for example newborn, trauma centre) produce unstable rates.
