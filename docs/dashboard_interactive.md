# Interactive dashboard

## What it is
`dashboard/interactive_dashboard.html` is a single page with four filters: age group, admission type, discharge destination and gender. Changing any filter redraws every panel and the headline numbers.

- **Headline tiles:** visits, 30-day readmission rate, share with a medicine change, average stay, share with an A1C test.
- **Panels:** readmission rate by age (Q1); readmission rate for changed vs unchanged medicine by age (Q2); average days in hospital for the six largest discharge destinations (Q3); A1C testing by age (Q4).
- **Hover** any bar for the rate and the visit count behind it. Bars for groups with fewer than 100 visits are drawn faded, because their rates are not reliable.
- **Table view** (expand under the charts) lists the same numbers by age group for the current selection.
- It follows the system light or dark setting.

![Interactive dashboard](../dashboard/interactive_dashboard.png)

## How to open it
GitHub shows HTML files as code, so download the file (or clone the repository) and open it in a browser. It loads the Plotly charting library from a CDN, so it needs an internet connection.

To rebuild it after changing the data:

```
pip3 install pandas
python3 dashboard/make_interactive_dashboard.py
```

The script reads the raw data and the mapping files, writes `results/dashboard_data.csv`, and inserts that data into `dashboard/interactive_template.html` to make the dashboard. It stops with an error if the totals do not match the SQL results (101,766 visits, 11,357 readmitted, 47,011 changed, 17,018 A1C tested).

## Why HTML and not Power BI or Tableau
Power BI Desktop only runs on Windows, and Tableau Desktop needs a paid licence, so neither could be built and tested on this project's machine (a Mac). The HTML version has the same interactive filters, needs no software beyond a browser, and is generated from code, so it can be rebuilt and checked automatically.

The same data is ready for Power BI or Tableau. `results/dashboard_data.csv` has one row for each combination of filters, with counts and totals instead of percentages. Rates are therefore always correct when filters are combined: sum the counts first, then divide.

| Column | Meaning |
|---|---|
| `age_group`, `admission_type_label`, `discharge_label`, `gender` | Filter fields |
| `medicine_changed`, `a1c_tested` | Yes / No |
| `visits` | Number of visits in the row |
| `readmitted_within_30` | Visits readmitted within 30 days |
| `total_days_in_hospital`, `total_lab_procedures`, `total_medications` | Sums, for averages |

### Rebuilding in Power BI
1. Get Data → Text/CSV → `results/dashboard_data.csv`.
2. Create measures:
   ```
   Visits = SUM(dashboard_data[visits])
   Readmission rate = DIVIDE(SUM(dashboard_data[readmitted_within_30]), [Visits])
   Average stay = DIVIDE(SUM(dashboard_data[total_days_in_hospital]), [Visits])
   A1C tested rate = DIVIDE(CALCULATE([Visits], dashboard_data[a1c_tested] = "Yes"), [Visits])
   Change rate = DIVIDE(CALCULATE([Visits], dashboard_data[medicine_changed] = "Yes"), [Visits])
   ```
3. Add slicers for the four filter fields. Use clustered column charts with `age_group` on the axis, and `medicine_changed` as the legend for the Q2 panel.

### Rebuilding in Tableau
1. Connect → Text file → `results/dashboard_data.csv`.
2. Create calculated fields, for example `SUM([readmitted_within_30]) / SUM([visits])` for the readmission rate and `SUM([total_days_in_hospital]) / SUM([visits])` for the average stay.
3. Show the four filter fields as filters applied to all worksheets that use this data source.

## Checks
`tests/check_results.py` checks the dashboard data. The totals must match, and grouping it by age group and admission type must reproduce Q1, Q2b and Q4a exactly. The page itself was checked in a headless browser. With the filters set to Elective and ages 20–30, it shows 287 visits, 22 readmitted (7.7%), 128 changed and 60 A1C tested, the same as the saved SQL results for that group.
