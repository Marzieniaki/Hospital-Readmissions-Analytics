# Hospital Readmissions Analytics

A SQL star-schema analysis of 30-day hospital readmissions for 101,766 inpatient visits of patients with diabetes. The project cleans the UCI dataset, loads it into a SQLite star schema, answers four business questions with SQL, and summarizes the results in a dashboard.

**About:** SQL and SQLite analysis of 30-day readmissions, with documented cleaning, a star schema, and a Python-generated dashboard. Dataset: UCI Diabetes 130-US hospitals, 1999–2008.

[Results](docs/results_q1.md) · [Final summary](docs/final_summary.md) · [Schema](docs/schema.md) · [Data dictionary](docs/data_dictionary.md) · [Cleaning log](docs/cleaning_log.md) · [Analysis SQL](sql/04_analysis.sql)

![Dashboard summary](dashboard/dashboard_summary.png)

## Business questions

1. **Readmission rate by age group and admission type.** A visit counts as readmitted when `readmitted = '<30'`. The denominator is all visits in the group.
2. **Medicine change and readmission.** A medicine change is `change_flag = 'Ch'`. Readmission rates are compared for changed and unchanged visits, overall and within each age group and admission type.
3. **Length of stay, labs, and medicines.** Averages of `time_in_hospital`, `num_lab_procedures`, and `num_medications` by admission type and discharge destination.
4. **A1C testing.** A visit counts as tested when `a1c_result <> 'None'`, by age group and admission type.

## Key results

| Question | Result |
|---|---|
| 1. Readmission rate | 11.16% overall (11,357 of 101,766). Highest for ages 20–30 at 14.2%. |
| 2. Medicine change | 11.82% for changed visits vs 10.59% for unchanged. Changed visits are higher in 20 of 24 large groups. |
| 3. Length of stay | 4.4 days on average. 3.7 days when discharged home, 5.8 days when transferred to a skilled nursing facility. |
| 4. A1C testing | 16.7% of visits. Highest for ages 20–30 (27.0%), lowest for ages 90–100 (11.5%). |
| Readmission model | Cross-validated AUC 0.67 with 44 features; 0.665 with the top 5. Prior inpatient visits and discharge destination matter most. |

Each question has a write-up in `docs/`: [Q1](docs/results_q1.md), [Q2](docs/results_q2.md), [Q3](docs/results_q3.md), [Q4](docs/results_q4.md). The saved query outputs are in `results/`.

## How the project is built

The raw visit table is loaded unchanged, then cleaned into `diabetic_clean`. Coded missing values (`?`) are labelled "Unknown" rather than dropped, so all 101,766 visits stay in every analysis. Admission, discharge, and source codes are mapped to readable labels using the three lookup files in `data/processed/`.

The cleaned data is loaded into a star schema in `sql/03_load.sql`. The central table, `fact_visits`, holds one row per visit and links to dimension tables for patient, admission type, admission source, discharge, and specialty. The grain and column placement are described in [`docs/schema.md`](docs/schema.md).

Each analysis query in `sql/04_analysis.sql` is paired with a total check, which must return 101,766. Readmitted visits are checked against 11,357.

## Quick start

Requirements: DB Browser for SQLite (https://sqlitebrowser.org). For the dashboard and model, Python 3 with `matplotlib`, `pandas`, and `scikit-learn`.

1. **Import the CSV files** in DB Browser (File → Import → Table from CSV file), with **Column names in first line** ticked:
   - `data/raw/diabetic_data.csv` → `diabetic_data`
   - `data/processed/map_admission_type.csv` → `map_admission_type`
   - `data/processed/map_discharge.csv` → `map_discharge`
   - `data/processed/map_source.csv` → `map_source`
2. **Build the cleaned table.** In Execute SQL, run `sql/02_clean.sql`.
3. **Create the schema.** Run `sql/01_schema.sql`.
4. **Load the star schema.** Run `sql/03_load.sql`. Check that `fact_visits` has 101,766 rows.
5. **Run the analysis.** Run each query in `sql/04_analysis.sql` on its own (select it, then press Cmd/Ctrl + Return).
6. **Rebuild the dashboard** from the project folder:

   ```
   pip3 install matplotlib
   python3 dashboard/make_dashboard.py
   ```

   This reads `results/*.csv` and writes `dashboard/dashboard_summary.png`.
7. **Run the model** (about 5 minutes):

   ```
   pip3 install pandas scikit-learn
   python3 model/readmission_model.py
   ```

Steps 2 to 4 must run in order. Each script clears its own tables first, so re-running it is safe.

## Readmission model

`model/readmission_model.py` predicts whether a visit is followed by a readmission within 30 days. It compares logistic regression, random forest, and gradient boosting with 5-fold cross-validation split by patient, keeps a held-out test set of patients, ranks features with permutation importance, and retrains on the top 3 to 5 features.

| Model | Features | Cross-validated AUC | Test AUC |
|---|---|---|---|
| Logistic regression | 44 | 0.665 | 0.659 |
| Random forest | 44 | 0.670 | 0.665 |
| Gradient boosting | 44 | 0.671 | 0.666 |
| Gradient boosting, top 5 features | 5 | 0.665 | 0.658 |
| Gradient boosting, top 3 features | 3 | 0.660 | 0.654 |

Prior inpatient visits and discharge destination are by far the most important features. Five features perform almost as well as all 44, but the model ranks visits by risk and is not reliable for individual patients. See [`docs/results_model.md`](docs/results_model.md).

## Dashboard

`dashboard/make_dashboard.py` draws four panels from the saved results: readmission rate by age (Q1), changed vs unchanged medicine (Q2), days in hospital by discharge destination (Q3), and A1C testing by age (Q4). The image is `dashboard/dashboard_summary.png`.

## Data

- **Source:** [UCI Machine Learning Repository, Diabetes 130-US hospitals for years 1999–2008](https://archive.ics.uci.edu/dataset/296/diabetes+130-us+hospitals+for+years+1999-2008)
- **License:** CC BY 4.0
- **Unit of analysis:** one inpatient visit. Only encounters with a diabetes diagnosis, a stay of 1–14 days, and labs and medications are included.
- **Sensitive attributes:** age, gender, and race are present. The analysis reports only aggregated rates.

## Limitations

- All findings are associations. The dataset does not record severity, comorbidities, or the reason for each treatment, so the medicine-change result (Q2) is not adjusted for patient differences.
- The data covers 1999–2008 and 130 US hospitals. Current practice may differ.
- Several groups are small, such as Newborn and Trauma Center. Their rates are not reliable.

## Project structure

```
data/raw/        Original dataset and ID mapping file (unedited)
data/processed/  Mapping tables, one CSV per lookup
sql/             Schema, clean, load, and analysis scripts, in run order
docs/            Data dictionary, cleaning log, schema, results write-ups, final summary
results/         Saved query and model outputs (CSV)
model/           Readmission model script
dashboard/       Dashboard script and image
```

## Skills

SQL (SQLite): star-schema design, `JOIN`, `LEFT JOIN`, `GROUP BY`, conditional aggregation, `NULLIF`, common table expressions, window functions (`RANK`, `SUM() OVER`), data cleaning and mapping. Python: `pandas` and `scikit-learn` for modelling (cross-validation, class weighting, permutation importance), `matplotlib` for the dashboard. Data documentation, reconciliation checks, and Git and GitHub version control.

## License

Data: CC BY 4.0 (see Data above).
