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
8. **Adjusted the medicine-change result:** fitted logistic regressions with patient-clustered standard errors to test whether the Q2 gap holds after accounting for patient differences, with sensitivity checks and an age interaction.
9. **Built an interactive dashboard:** a browser page with filters for age group, admission type, discharge destination and gender, plus a data file ready for Power BI or Tableau.
10. **Compared A1C testing with more recent data:** reproduced the published testing rate for this database with a new SQL query (Query 6) and compared it with a 2015–2019 US study.
11. **Added automated tests:** a script that rebuilds the database from the raw files, re-runs every query and checks every saved result (22 checks, all passing).

## Findings

- **Readmissions (Q1):** 11.16% of visits were followed by readmission within 30 days. Ages 20–30 had the highest rate at 14.2%. Emergency and Urgent admissions were higher than Elective in most groups.
- **Medicine change (Q2):** visits with a medicine change had a readmission rate of 11.82%, compared with 10.59% for unchanged visits. The gap was largest for ages 20–30. This is an association, not evidence that the change caused the difference.
- **Medicine change, adjusted:** the gap disappears after adjusting for patient differences. The odds ratio falls from 1.12 to 1.00 (95% CI 0.96–1.05), and the adjusted rates are 11.40% vs 11.38%. It came mainly from the "not changed" group including patients on no diabetes medicine, who are readmitted less often. Ages 20–30 and 90–100 may be exceptions, but both groups are small and need confirming.
- **Length of stay and care (Q3):** the average stay was 4.4 days. Patients discharged home stayed 3.7 days, and those transferred to a skilled nursing facility stayed 5.8 days. Patients sent home with home health received more medicines on average.
- **A1C testing (Q4):** 16.7% of visits included an A1C test. Testing was highest for ages 20–30 (27.0%) and lowest for ages 90–100 (11.5%).
- **A1C testing vs recent data:** counted per patient, the rate is 18.4%, matching the published figure for this database. A 2015–2019 study of five US hospitals found 38% with an A1C during the stay or in the 90 days before. Testing appears to have risen, but it is still far below the recommendation to test every inpatient with diabetes who lacks a recent result.

- **Prediction (model):** cross-validated AUC of 0.67 with 44 features. Five features (prior inpatient visits, discharge destination, primary diagnosis group, payer, prior emergency visits) reach 0.665. The model ranks risk but is not reliable for individual patients.

## Limits
- All findings are associations. The adjusted analysis accounts only for what the data record, not for unrecorded severity, comorbidities, or treatment reasons.
- The dataset has no visit dates, so the A1C trend relies on a published study with a wider definition.
- The data covers 1999–2008, so current practice may differ.
- Several groups are small, and their rates are not reliable.

## What I would do next
The three earlier next steps are done: the adjusted medicine-change analysis, the interactive dashboard, and the comparison with recent A1C data. Remaining ideas:
- Check the possible age-group exceptions (ages 20–30 and 90–100) in another dataset.
- Get credentialed access to MIMIC-IV (2008–2019) to measure the A1C testing trend year by year with the same queries.
- Build the dashboard in Power BI or Tableau from `results/dashboard_data.csv`, for a team that uses those tools.

## Skills used
SQL (SQLite) including CTEs and window functions, star schema design, data cleaning, aggregation and checks, Python (pandas, scikit-learn, statsmodels, matplotlib), cross-validation, feature importance, adjusted logistic regression with clustered standard errors, interactive dashboards (JavaScript, Plotly), automated testing, comparison with published research, Git and GitHub, technical documentation.
