# Final summary: 30-day readmissions and care in diabetic hospital visits

## Goal
Answer four questions about 30-day hospital readmissions for diabetic patients, using a clean star schema in SQLite and a summary dashboard.

## Data
UCI "Diabetes 130-US hospitals for years 1999–2008" (CC BY 4.0). 101,766 visits, 50 columns. Each row is one inpatient visit.

## What I did
1. **Explored and documented the data:** wrote a data dictionary for all 50 columns and identified the mapping file's code values.
2. **Cleaned the data:** labelled missing values as "Unknown" and kept all visits. Mapped admission, discharge, and source codes to readable labels. Logged each decision.
3. **Built a star schema:** one visit fact table linked to lookup tables. Checked the load against row totals.
4. **Answered four business questions in SQL:** each query was checked against the 101,766 total. Results were saved as CSV files.
5. **Built a dashboard:** a Python script that generates a four-panel summary image from the results.
6. **Extended the SQL:** added a window-function query that ranks age groups within each admission type.
7. **Built a prediction model:** compared logistic regression, random forest, and gradient boosting with patient-grouped cross-validation and a held-out test set, ranked features by permutation importance, and retrained on the top 3 to 5 features.

## Findings

- **Readmissions (Q1):** 11.16% of visits were followed by readmission within 30 days. Ages 20–30 had the highest rate at 14.2%. Emergency and Urgent admissions were higher than Elective in most groups.
- **Medicine change (Q2):** visits with a medicine change had a readmission rate of 11.82%, compared with 10.59% for unchanged visits. The gap was largest for ages 20–30. This is an association, not evidence that the change caused the difference.
- **Length of stay and care (Q3):** the average stay was 4.4 days. Patients discharged home stayed 3.7 days, and those transferred to a skilled nursing facility stayed 5.8 days. Patients sent home with home health received more medicines on average.
- **A1C testing (Q4):** 16.7% of visits included an A1C test. Testing was highest for ages 20–30 (27.0%) and lowest for ages 90–100 (11.5%).

- **Prediction (model):** cross-validated AUC of 0.67 with 44 features. Five features (prior inpatient visits, discharge destination, primary diagnosis group, payer, prior emergency visits) reach 0.665. The model ranks risk but is not reliable for individual patients.

## Limits
- All findings are associations. The data does not adjust for severity, comorbidities, or treatment reasons.
- The data covers 1999–2008, so current practice may differ.
- Several groups are small, and their rates are not reliable.

## What I would do next
- Adjust for patient severity or use a statistical model to test whether the medicine change effect holds.
- Build the same dashboard in Power BI or Tableau, with interactive filters.
- Check whether testing rates have changed with more recent data.

## Skills used
SQL (SQLite) including CTEs and window functions, star schema design, data cleaning, aggregation and checks, Python (pandas, scikit-learn, matplotlib), cross-validation, feature importance, Git and GitHub, technical documentation.
