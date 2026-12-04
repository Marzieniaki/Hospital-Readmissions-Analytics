# Hospital Readmissions Analytics

An end-to-end analysis of 30-day hospital readmissions across **101,766 inpatient visits by patients with diabetes** at 130 US hospitals. The project models the data as a SQL star schema, answers four business questions in SQL, tests the main finding with adjusted statistical models, predicts readmission risk with machine learning, and presents the results in an interactive dashboard. Every saved result is checked automatically against the raw data.

**Stack:** SQL (SQLite) · Python (pandas, scikit-learn, statsmodels, matplotlib) · JavaScript and Plotly · Git

![Interactive dashboard](dashboard/interactive_dashboard.png)

## Key findings

1. **About 1 in 9 visits (11.2%) is followed by a readmission within 30 days.** Adults aged 20–30 have the highest rate, at 14.2%. Emergency and urgent admissions are readmitted more often than elective ones.
2. **A diabetes medicine change does not, on its own, predict readmission.** The raw comparison shows a gap: 11.8% for changed visits vs 10.6% for unchanged. After adjusting for patient differences, the odds ratio falls from 1.12 to **1.00 (95% CI 0.96–1.05)**. The raw gap was mostly a comparison artefact: the unchanged group includes patients on no diabetes medicine, who are readmitted less often.
3. **Only 16.7% of visits include an A1C test**, a standard check of long-term blood-sugar control. Testing falls with age, from 27.0% at ages 20–30 to 11.5% at ages 90–100. A 2015–2019 study found the rate had roughly doubled, but it is still far below the clinical guideline of testing every inpatient with diabetes who has no recent result.
4. **A patient's history matters more than anything about the current stay.** Prior inpatient admissions and discharge destination are by far the strongest predictors. The best model reaches a cross-validated ROC AUC of 0.67, and five features do almost as well as all 44. That is good enough to prioritise follow-up, but not to predict individual outcomes.
5. **Discharge destination is linked to length of stay.** The average stay is 4.4 days: 3.7 days for patients discharged home and 5.8 days for those transferred to a skilled nursing facility.

## Business questions and results

| # | Question | Result | Detail |
|---|---|---|---|
| 1 | How does the 30-day readmission rate vary by age group and admission type? | 11.16% overall; highest for ages 20–30 (14.2%) | [Q1](docs/results_q1.md) |
| 2 | Is a diabetes medicine change associated with readmission? | 11.82% vs 10.59% unadjusted; no difference after adjustment (OR 1.00) | [Q2](docs/results_q2.md) · [Adjusted analysis](docs/results_adjusted.md) |
| 3 | How do length of stay, lab tests and medicines vary by admission type and discharge destination? | 4.4 days on average; 3.7 days home vs 5.8 days to a nursing facility | [Q3](docs/results_q3.md) |
| 4 | Are patients receiving an A1C test, and has that changed since? | 16.7% of visits; 18.4% per patient, matching the published figure for this data | [Q4](docs/results_q4.md) · [Comparison with recent data](docs/results_a1c_recent.md) |
| — | How well can readmission be predicted, and from what? | Cross-validated AUC 0.67; 0.665 with the top 5 features | [Model](docs/results_model.md) |

A one-page overview is in the [executive summary](docs/final_summary.md).

## Approach

```
Raw CSV (101,766 visits, 50 columns)
  │  Documented cleaning: missing values labelled, never dropped; codes mapped to labels
  ▼
SQLite star schema: fact_visits + 5 dimension tables
  │  Analysis SQL: CTEs, conditional aggregation, window functions; every query reconciled to totals
  ▼
Results (CSV) ──► Statistical adjustment (statsmodels) ──► Prediction model (scikit-learn)
  │
  ▼
Interactive dashboard (HTML) · static summary (PNG) · Power BI / Tableau-ready dataset
```

- **Data modelling.** The data is a star schema with one row per visit in `fact_visits`. Dimension tables hold patient, admission type, admission source, discharge destination and medical specialty. See the [schema design](docs/schema.md).
- **Data quality.** Missing values (`?`) are labelled "Unknown" instead of dropped, so every analysis covers all 101,766 visits. Each decision is recorded in the [cleaning log](docs/cleaning_log.md), and every column is described in the [data dictionary](docs/data_dictionary.md).
- **SQL analysis.** The analysis queries are in [`sql/04_analysis.sql`](sql/04_analysis.sql). Each is paired with a reconciliation check against the known totals (101,766 visits, 11,357 readmissions). They use CTEs, `NULLIF` guards, and the window functions `RANK`, `ROW_NUMBER` and `SUM() OVER`.
- **Causal caution.** The medicine-change finding is tested with logistic regression:
  - adjusted step by step for demographics, admission details and severity measures
  - standard errors clustered by patient
  - two sensitivity analyses
  - a test for differences by age
- **Prediction.** Logistic regression, random forest and gradient boosting are compared. Cross-validation is split by patient, so no patient appears on both sides of a split, and a separate group of patients is held out for the final test. Features are ranked by permutation importance, and a reduced-feature model is tested.
- **External validation.** The A1C testing rate is recalculated the way the original published study defined it, and reproduces its 18.4%. It is then compared with more recent published data.
- **Testing.** [`tests/check_results.py`](tests/check_results.py) rebuilds the database from the raw files, runs every SQL script and checks all saved outputs. It runs 25 checks, needs only the Python standard library, and fails if any saved number changes.

## Dashboards

- **Interactive:** [`dashboard/interactive_dashboard.html`](dashboard/interactive_dashboard.html) has filters for age group, admission type, discharge destination and gender, and redraws every panel and headline figure when they change. It follows the system light or dark setting and includes a table view. Download it and open it in a browser. The same data is published as [`results/dashboard_data.csv`](results/dashboard_data.csv) for Power BI or Tableau. See the [dashboard documentation](docs/dashboard_interactive.md).
- **Static:** [`dashboard/dashboard_summary.png`](dashboard/dashboard_summary.png) is a four-panel summary image for reports.

## Reproducing the analysis

Requirements:
- the `sqlite3` command-line shell, version 3.32 or later (included with macOS and most Linux systems)
- Python 3 with the packages in [`requirements.txt`](requirements.txt)

```bash
# 1. Build the database (imports the CSVs, cleans, creates and loads the star schema)
sqlite3 readmissions.db < sql/build_database.sql

# 2. Run the analysis queries
sqlite3 -header -csv readmissions.db < sql/04_analysis.sql

# 3. Verify every saved result against the raw data (standard library only)
python3 tests/check_results.py

# 4. Models and dashboards
pip install -r requirements.txt
python3 model/medicine_change_adjusted.py          # adjusted analysis, under a minute
python3 model/readmission_model.py                 # prediction model, about 5 minutes
python3 dashboard/make_interactive_dashboard.py    # interactive dashboard and its dataset
python3 dashboard/make_dashboard.py                # static summary image
```

The SQL also runs in [DB Browser for SQLite](https://sqlitebrowser.org). Import the four CSV files listed in `sql/build_database.sql` with their header rows, then run `02_clean.sql`, `01_schema.sql` and `03_load.sql`, in that order.

## Repository structure

```
data/raw/          Source dataset and ID mapping file (unchanged)
data/processed/    Code-to-label lookup tables
sql/               Build script, cleaning, schema, load and analysis SQL
model/             Adjusted medicine-change analysis and readmission prediction model
dashboard/         Interactive and static dashboards and the scripts that build them
results/           Saved query, model and dashboard outputs (CSV)
docs/              Results write-ups, executive summary, schema, data dictionary, cleaning log
tests/             Automated checks of every saved result against the raw data
```

## Data

- **Source:** [UCI Machine Learning Repository: Diabetes 130-US Hospitals for Years 1999–2008](https://archive.ics.uci.edu/dataset/296/diabetes+130-us+hospitals+for+years+1999-2008), licensed under CC BY 4.0.
- **Unit of analysis:** one inpatient visit, 101,766 in total, from 71,518 patients. The source includes only visits with a diabetes diagnosis, a stay of 1–14 days, and recorded lab tests and medications.
- **Privacy:** the data is de-identified. Age, gender and race are present, and this project reports them only as aggregate rates.

## Limitations

- **Observational data.** The adjusted analysis accounts for the recorded variables. Disease severity, medication doses, the reason for treatment changes and follow-up after discharge are not recorded.
- **Time period.** The data covers 1999–2008 and has no visit dates, so trends within the period cannot be measured.
- **Small groups.** Some groups, such as newborn and trauma-centre admissions, contain few visits, and their rates are not reliable. The dashboard fades groups with fewer than 100 visits.
- **Recent comparison.** The comparison with recent A1C testing uses one published study with a wider definition of "tested". It indicates the direction of change, not its exact size.
