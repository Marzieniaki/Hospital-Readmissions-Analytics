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

Query 2b (by age group and admission type): pending.

## Limits
- This is an association, not proof that a medicine change causes a different outcome.
- Patients whose medicines were changed may differ in other ways (for example, how sick they were). The data does not let us adjust for these differences, so the comparison is not like-for-like.
- Very small groups, such as Newborn or Trauma Center, can produce unreliable rates.
