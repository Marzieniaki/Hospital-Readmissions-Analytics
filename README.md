# Hospital Readmissions Analytics

A SQL analysis of 30-day hospital readmissions for diabetic patients. The project cleans a 101,766-visit dataset, builds a star schema in SQLite, answers four business questions with SQL, and presents the results in a dashboard.

**Status:** Complete. SQL analysis, results, and a summary dashboard are finished. An interactive Power BI or Tableau dashboard is planned as a next step.

## Key results

| Question | Finding |
|---|---|
| Q1: 30-day readmission rate by age and admission type | 11.16% overall. Highest for ages 20–30 (14.2%). Emergency and Urgent admissions are higher than Elective in most groups. |
| Q2: Does a medicine change relate to readmission? | Changed-medicine visits: 11.82%. Unchanged: 10.59%. Higher in 20 of 24 large age and admission groups. Association only. |
| Q3: Length of stay, labs, and medicines | Average stay 4.4 days. Discharged home: 3.7 days. Transferred to a skilled nursing facility: 5.8 days. |
| Q4: A1C testing | 16.7% of visits had an A1C test. Highest for ages 20–30 (27.0%), lowest for ages 90–100 (11.5%). |

Full write-ups: `docs/results_q1.md` to `docs/results_q4.md`. Final summary: `docs/final_summary.md`.

## Business questions

1. **What is the 30-day readmission rate, and how does it vary by age group and admission type?**
   30-day readmission = `readmitted = '<30'`. The denominator is all visits.
2. **Do patients whose diabetes medicine was changed during the stay have a different readmission rate?**
   Medicine change = `change_flag = 'Ch'`.
3. **How long do patients stay, and how many labs and medicines do they receive, by admission type and discharge destination?**
4. **Are patients getting their A1C tested, and does testing vary by age group or admission type?**
   Tested = `a1c_result <> 'None'`.

## Data

- **Source:** "Diabetes 130-US hospitals for years 1999–2008", UCI Machine Learning Repository.
  https://archive.ics.uci.edu/dataset/296/diabetes+130-us+hospitals+for+years+1999-2008
- **License:** Creative Commons Attribution 4.0 International (CC BY 4.0).
- **One row:** one hospital visit (inpatient encounter) for a patient with diabetes. 101,766 rows, 50 original columns.
- **Scope:** only encounters that were inpatient, had a diabetes diagnosis, lasted 1–14 days, and had labs and medications. The results describe this group, not all hospital patients.
- **Sensitive attributes:** age, gender, and race are included. The analysis is aggregated, and no individual is identified.

The raw file is kept unedited in `data/raw/`.

## Project structure

```
data/raw/             Original dataset and ID mapping file (unedited)
data/processed/       Mapping tables split into three CSV files
sql/                  SQL scripts, run in order (see How to run)
docs/                 Data dictionary, cleaning log, schema notes, results write-ups
results/              Saved query results (CSV) for each business question
dashboard/            Dashboard image and the script that builds it
```

## How to run

You need **DB Browser for SQLite** (free, https://sqlitebrowser.org) and, for the dashboard only, Python 3 with `matplotlib` (`pip install matplotlib`).

1. **Import the data into DB Browser.** Create a new database file. Use File → Import → Table from CSV file, and tick **"Column names in first line"** for each file:
   - `data/raw/diabetic_data.csv` → table `diabetic_data`
   - `data/processed/map_admission_type.csv` → table `map_admission_type`
   - `data/processed/map_discharge.csv` → table `map_discharge`
   - `data/processed/map_source.csv` → table `map_source`
2. **Build the cleaned table.** Open the Execute SQL tab, paste `sql/02_clean.sql`, and run it. It creates `diabetic_clean` with readable labels.
3. **Create the star schema.** Paste `sql/01_schema.sql` and run it. This creates empty tables.
4. **Load the star schema.** Paste `sql/03_load.sql` and run it. This fills the tables. Check that `fact_visits` has 101,766 rows.
5. **Run the analysis.** Open `sql/04_analysis.sql`. Run each query on its own (select it and press Cmd/Ctrl + Return). Query "a" in each section gives the grid, and query "b" is a total check that should equal 101,766 (for question 1, the 1b check).
6. **Build the dashboard.** From the project folder, run:
   ```
   python3 dashboard/make_dashboard.py
   ```
   This reads `results/*.csv` and writes `dashboard/dashboard_summary.png`.

Steps 2 to 4 must run in this order. Re-running them is safe, because each script drops or clears its tables first.

## Dashboard

![Dashboard summary](dashboard/dashboard_summary.png)

The dashboard shows four charts: readmission rate by age (Q1), changed vs unchanged medicine (Q2), days in hospital by discharge destination (Q3), and A1C testing by age (Q4).

## Method and design

- **Star schema:** one fact table (`fact_visits`, one row per visit) with lookup tables for age, specialty, admission type, admission source, discharge, and patient. The design is described in `docs/schema.md`, with a diagram in `docs/schema.png`.
- **Cleaning:** missing values coded as `?` are labelled "Unknown" and kept, so no visits are dropped. Code values with no label in the mapping file are kept and labelled "Unknown". Decisions and counts are in `docs/cleaning_log.md`.
- **Checks:** every analysis query is checked against the total of 101,766 visits, and the readmitted totals are checked against 11,357.
- **Definitions:** see `docs/data_dictionary.md` for all 50 columns.

## Tech stack

| Area | Tools |
|---|---|
| Languages | SQL (SQLite dialect), Python 3 |
| Database | SQLite, DB Browser for SQLite |
| Visualization | matplotlib |
| Version control | Git, GitHub |
| Documentation | Markdown |

## Skills demonstrated

- **SQL (SQLite):** star schema design, primary and foreign keys, `JOIN`, `LEFT JOIN`, `GROUP BY`, conditional aggregation with `CASE WHEN`, `NULLIF` for safe division, `ROUND`, `TRIM`, and table creation and loading.
- **Data cleaning:** identifying missing values, deciding how to handle each column, documenting decisions, and checking row counts after each step.
- **Data modelling:** designing a star schema and documenting its grain.
- **Analysis and reporting:** framing business questions, computing rates and averages, checking totals, and stating limits.
- **Data visualization:** building a dashboard with Python and matplotlib from saved results.
- **Version control:** Git and GitHub. Each step is committed with a clear message.
- **Documentation:** data dictionary, cleaning log, schema notes, and results write-ups.

## Limitations

- Results are associations. The data does not show cause.
- Patients whose medicine was changed may differ in severity from those whose medicine was not. This analysis does not adjust for those differences.
- The dataset covers 1999–2008 and 130 US hospitals. Current practice may differ.
- Some groups are very small (for example Newborn and Trauma Center), and their rates are not reliable.

## Author

Marzieh. This project was built as a portfolio piece for data analyst and data engineering roles. Questions and feedback are welcome.
