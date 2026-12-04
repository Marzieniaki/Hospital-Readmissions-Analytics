"""Build the interactive dashboard and its Power BI / Tableau-ready data file.

Run from the project root (after: pip3 install pandas):
    python3 dashboard/make_interactive_dashboard.py

Outputs
    results/dashboard_data.csv           one row per combination of age group, admission type,
                                         discharge destination, gender, medicine change and
                                         A1C testing, with visit counts and totals. Load it into
                                         Power BI or Tableau to rebuild the dashboard there.
    dashboard/interactive_dashboard.html a single page with filters (age group, admission type,
                                         discharge destination, gender) that redraws all four
                                         panels. Open it in a browser (it loads Plotly from a CDN).

Labels follow sql/02_clean.sql: mapping codes become readable labels and 'NULL' becomes 'Unknown'.
"""
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw" / "diabetic_data.csv"
MAPS = ROOT / "data" / "processed"
CUBE = ROOT / "results" / "dashboard_data.csv"
HTML = ROOT / "dashboard" / "interactive_dashboard.html"
TEMPLATE = ROOT / "dashboard" / "interactive_template.html"

EXPECTED = {"visits": 101766, "readmitted_within_30": 11357, "changed": 47011, "a1c_tested": 17018}


def labels(file, key):
    m = pd.read_csv(MAPS / file, dtype=str, keep_default_na=False)
    m["description"] = m["description"].str.strip().replace("NULL", "Unknown")
    return dict(zip(m[key], m["description"]))


def build_cube():
    df = pd.read_csv(RAW, dtype=str, keep_default_na=False)
    df["age_group"] = df["age"]
    df["admission_type_label"] = df["admission_type_id"].map(
        labels("map_admission_type.csv", "admission_type_id"))
    df["discharge_label"] = df["discharge_disposition_id"].map(
        labels("map_discharge.csv", "discharge_disposition_id"))
    assert df[["admission_type_label", "discharge_label"]].notna().all().all(), "unmapped code"
    df["medicine_changed"] = df["change"].map({"Ch": "Yes", "No": "No"})
    df["a1c_tested"] = (df["A1Cresult"] != "None").map({True: "Yes", False: "No"})
    df["readmitted_within_30"] = (df["readmitted"] == "<30").astype(int)
    for col in ("time_in_hospital", "num_lab_procedures", "num_medications"):
        df[col] = pd.to_numeric(df[col])

    keys = ["age_group", "admission_type_label", "discharge_label", "gender",
            "medicine_changed", "a1c_tested"]
    cube = (df.groupby(keys, as_index=False)
              .agg(visits=("encounter_id", "size"),
                   readmitted_within_30=("readmitted_within_30", "sum"),
                   total_days_in_hospital=("time_in_hospital", "sum"),
                   total_lab_procedures=("num_lab_procedures", "sum"),
                   total_medications=("num_medications", "sum")))

    totals = {"visits": int(cube["visits"].sum()),
              "readmitted_within_30": int(cube["readmitted_within_30"].sum()),
              "changed": int(cube.loc[cube["medicine_changed"] == "Yes", "visits"].sum()),
              "a1c_tested": int(cube.loc[cube["a1c_tested"] == "Yes", "visits"].sum())}
    assert totals == EXPECTED, f"Dashboard totals do not match the SQL results: {totals}"
    return cube


def main():
    cube = build_cube()
    cube.to_csv(CUBE, index=False)
    columns = list(cube.columns)
    payload = {"columns": columns, "rows": cube.values.tolist()}
    page = TEMPLATE.read_text().replace("__DATA__", json.dumps(payload, separators=(",", ":"),
                                                                default=int))
    HTML.write_text(page)
    print(f"Saved {CUBE.relative_to(ROOT)} ({len(cube):,} rows; totals match: "
          f"{EXPECTED['visits']:,} visits, {EXPECTED['readmitted_within_30']:,} readmitted, "
          f"{EXPECTED['changed']:,} changed, {EXPECTED['a1c_tested']:,} A1C tested)")
    print(f"Saved {HTML.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
