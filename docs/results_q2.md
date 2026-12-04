# Business Question 2: Medicine change and 30-day readmission

## Question
Do patients whose diabetes medicine was changed during the stay have a different 30-day readmission rate from patients whose medicine was not changed?

## Why it matters
If a medicine change is linked to fewer readmissions, that could point to a useful practice. If it is linked to more readmissions, it may flag patients who need closer follow-up. Either way, the answer helps the hospital decide where to focus.

## Method
- Queries: `sql/04_analysis.sql`, Query 2a (overall) and Query 2b (by age group and admission type).
- `change_flag = 'Ch'` means the medicine was changed. `change_flag = 'No'` means it was not.
- A visit counts as readmitted when `readmitted = '<30'`.
- Change rate = changed visits / all visits in the group x 100.
- Readmission rate (changed) = readmitted changed visits / changed visits x 100.
- Readmission rate (unchanged) = readmitted unchanged visits / unchanged visits x 100.
- Query 2b uses NULLIF so a group with no changed or no unchanged visits shows an empty value instead of an error.

## Checks to run
- In Query 2a, the two rows should add up to 101,766 visits.
- In Query 2b, the changed and unchanged visits within each group should add up to that group's total visits.

## Results

### Query 2a: overall, changed vs unchanged

| Medicine change | Total visits | Readmitted within 30 days | Readmission rate |
|---|---|---|---|
| Changed (`Ch`) | 47,011 | 5,558 | 11.82% |
| Not changed (`No`) | 54,755 | 5,799 | 10.59% |

- Checks: 47,011 + 54,755 = 101,766 visits, and 5,558 + 5,799 = 11,357 readmissions, both matching the dataset.
- Changed visits had a readmission rate about 1.2 percentage points higher than unchanged visits.
- Medicine was changed in about 46% of visits.

Query 2b (by age group and admission type): full table in `results/q2b_change_by_age_admission.csv`.

- Checks: the 71 rows add up to 101,766 visits, 47,011 changed, and 54,755 unchanged, matching Query 2a.
- Blank cells appear where a group has no visits in one of the two categories (for example, Newborn with no changed visits). The NULLIF in the query prevents a divide-by-zero error here, so these blanks are expected.
- Among the 24 groups with at least 200 visits, the readmission rate for changed visits is higher than for unchanged visits in 20 of them. It is lower in 4: ages 30-40 Emergency, 50-60 Urgent, 60-70 Emergency, and 70-80 Urgent. The differences in those four are small, under about 1.5 points.
- The gap is largest in ages 20-30 (for example, Urgent: 24.8% changed vs 11.5% unchanged; Elective: 13.3% vs 3.1%) and in Elective admissions across most ages.
- Changed visits make up about 40% to 60% of most groups, with lower shares in some groups.
- Limit: this remains an association. Changed-medicine visits may differ in severity or complexity, which this query does not adjust for. The adjusted analysis below does.

## Follow-up: adjusted analysis
`model/medicine_change_adjusted.py` repeats this comparison with logistic regression, adjusting for demographics, admission details, severity and care measures. **The gap disappears:** the odds ratio falls from 1.12 to 1.00 (95% CI 0.96–1.05). Most of the original gap comes from the "not changed" group including patients on no diabetes medicine, who are readmitted less often. Full results: [`results_adjusted.md`](results_adjusted.md).

## Limits
- This is an association, not proof that a medicine change causes a different outcome.
- Patients whose medicines were changed may differ in other ways (for example, how sick they were). This query does not adjust for these differences. See the adjusted analysis above.
- Very small groups, such as Newborn or Trauma Center, can produce unreliable rates.
