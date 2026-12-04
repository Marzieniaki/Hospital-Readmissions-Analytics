# Interactive dashboard

![Interactive dashboard](../dashboard/interactive_dashboard.png)

## Overview
[`dashboard/interactive_dashboard.html`](../dashboard/interactive_dashboard.html) is a self-contained page that answers the four business questions in one view. Four filters (age group, admission type, discharge destination and gender) redraw every panel and headline figure together.

| Element | Content |
|---|---|
| Headline tiles | Visits, 30-day readmission rate, medicine change rate, average length of stay, A1C testing rate |
| Panel 1 (Q1) | Readmission rate by age group |
| Panel 2 (Q2) | Readmission rate, medicine changed vs not changed, by age group |
| Panel 3 (Q3) | Average length of stay for the six largest discharge destinations |
| Panel 4 (Q4) | A1C testing rate by age group |
| Table view | The same figures by age group for the current selection |

Design choices:
- **Small groups:** bars for groups with fewer than 100 visits are drawn faded, because their rates are unstable. Hovering shows the rate and its visit count.
- **Colour:** a validated, colour-blind-safe palette, with separate light and dark themes that follow the system setting.
- **Accessibility:** a table view gives the same numbers without the charts.

**To view it,** download the file and open it in any modern browser; GitHub displays HTML as source code. Charts are drawn with Plotly, loaded from its CDN.

## Build
```
python3 dashboard/make_interactive_dashboard.py
```
The script:
1. Reads the raw data and the mapping tables, applying the same labels as `sql/02_clean.sql`.
2. Aggregates the visits into `results/dashboard_data.csv`.
3. Embeds that data in `dashboard/interactive_template.html` to produce the dashboard.

The build stops with an error if the totals do not match the SQL results (101,766 visits, 11,357 readmissions, 47,011 medicine changes, 17,018 A1C tests).

## Data model for BI tools
`results/dashboard_data.csv` (2,904 rows) holds one row per combination of filter values. It stores counts and sums, not percentages, so rates stay correct under any combination of filters: sum the counts first, then divide.

| Column | Description |
|---|---|
| `age_group`, `admission_type_label`, `discharge_label`, `gender` | Filter dimensions |
| `medicine_changed`, `a1c_tested` | Yes / No flags |
| `visits` | Visit count |
| `readmitted_within_30` | Visits readmitted within 30 days |
| `total_days_in_hospital`, `total_lab_procedures`, `total_medications` | Sums, for weighted averages |

**Power BI.** Import the CSV and define these measures:
```
Visits           = SUM(dashboard_data[visits])
Readmission rate = DIVIDE(SUM(dashboard_data[readmitted_within_30]), [Visits])
Average stay     = DIVIDE(SUM(dashboard_data[total_days_in_hospital]), [Visits])
A1C tested rate  = DIVIDE(CALCULATE([Visits], dashboard_data[a1c_tested] = "Yes"), [Visits])
Change rate      = DIVIDE(CALCULATE([Visits], dashboard_data[medicine_changed] = "Yes"), [Visits])
```

**Tableau.** Connect to the CSV and create calculated fields in the same way, for example `SUM([readmitted_within_30]) / SUM([visits])`. Apply the four dimension filters to all worksheets.

## Validation
- `tests/check_results.py` confirms that the dataset reproduces Q1, Q2b and Q4a exactly when grouped by age group and admission type.
- The page itself was tested in a headless browser. With the filters set to elective admissions, ages 20–30, it shows 287 visits, 22 readmissions (7.7%), 128 medicine changes and 60 A1C tests. These are identical to the SQL results for that group.
