"""Rebuild the database from scratch and check every saved result.

Run from the project root (standard library only, no installs needed):
    python3 tests/check_results.py

What it checks
1. SQL pipeline: imports the raw and mapping CSV files into an in-memory SQLite database (as
   DB Browser does, every column as text), runs sql/02_clean.sql, 01_schema.sql, 03_load.sql
   and every query in 04_analysis.sql, then compares the output with the saved CSV files in
   results/ (q1, q2b, q3a, q4a, q6) and checks the total-visit checks (101,766).
2. Dashboard data: results/dashboard_data.csv adds up to the same totals and, grouped by age
   group and admission type, reproduces Q1, Q2b and Q4a exactly.
3. Adjusted analysis: the unadjusted rows in results/q2_adjusted_medicine_change.csv match a
   direct count from the raw data, every odds ratio sits inside its confidence interval, and
   the by-age file covers all visits used.
Exits with status 1 if any check fails.
"""
import csv
import re
import sqlite3
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SQL = ROOT / "sql"
RESULTS = ROOT / "results"
TOTAL_VISITS, TOTAL_READMITTED = 101766, 11357
EXCLUDE_DISCHARGE = {"11", "13", "14", "19", "20", "21"}

failures = []


def check(condition, message):
    print(("  ok    " if condition else "  FAIL  ") + message)
    if not condition:
        failures.append(message)


def read_csv(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def import_csv(con, path, table):
    rows = read_csv(path)
    cols = list(rows[0].keys())
    con.execute(f'CREATE TABLE {table} ({", ".join(f"[{c}] TEXT" for c in cols)})')
    con.executemany(f'INSERT INTO {table} VALUES ({", ".join("?" * len(cols))})',
                    [tuple(r[c] for c in cols) for r in rows])


def statements(path):
    """Split a SQL file into (label, statement) pairs; label is the last '-- Query ...' comment."""
    out, buffer, label = [], "", None
    for line in path.read_text().splitlines(keepends=True):
        match = re.match(r"--\s*(Query \w+)", line)
        has_code = any(l.strip() and not l.strip().startswith("--") for l in buffer.splitlines())
        if match and not has_code:
            label = match.group(1)
        buffer += line
        if sqlite3.complete_statement(buffer):
            body = "\n".join(l for l in buffer.splitlines() if not l.strip().startswith("--"))
            if body.strip():
                out.append((label, buffer))
            buffer = ""
    return out


def same_table(actual, saved, name):
    """Compare query rows with saved CSV rows: same rows, numbers equal to 2 decimals."""
    def norm(value):
        if value is None or value == "":
            return ""
        try:
            return f"{float(value):.2f}"
        except ValueError:
            return str(value)
    a = sorted(tuple(norm(v) for v in row) for row in actual)
    s = sorted(tuple(norm(v) for v in row.values()) for row in saved)
    check(a == s, f"{name}: {len(a)} query rows match the saved CSV ({len(s)} rows)")


def check_sql():
    print("1. SQL pipeline rebuilt from the raw data")
    con = sqlite3.connect(":memory:")
    import_csv(con, ROOT / "data/raw/diabetic_data.csv", "diabetic_data")
    for name in ("map_admission_type", "map_discharge", "map_source"):
        import_csv(con, ROOT / f"data/processed/{name}.csv", name)
    for file in ("02_clean.sql", "01_schema.sql", "03_load.sql"):
        con.executescript((SQL / file).read_text())
    check(con.execute("SELECT COUNT(*) FROM fact_visits").fetchone()[0] == TOTAL_VISITS,
          "fact_visits has 101,766 rows")
    check(con.execute("SELECT COUNT(*) FROM fact_visits WHERE readmitted = '<30'").fetchone()[0]
          == TOTAL_READMITTED, "11,357 visits readmitted within 30 days")
    check(con.execute("SELECT COUNT(*) FROM diabetic_clean WHERE admission_type_label = 'Unknown'")
          .fetchone()[0] == 5291, "cleaning: 5,291 visits with admission type 'Unknown'")
    check(con.execute("SELECT COUNT(*) FROM diabetic_clean WHERE race_clean = 'Unknown'")
          .fetchone()[0] == 2273, "cleaning: 2,273 visits with race 'Unknown'")
    check(con.execute("SELECT COUNT(*) FROM diabetic_clean WHERE admission_type_label IS NULL "
                      "OR discharge_label IS NULL OR admission_source_label IS NULL").fetchone()[0] == 0,
          "cleaning: every admission, discharge and source code has a label")

    saved = {"Query 1a": "q1_readmission_by_age_admission.csv",
             "Query 2b": "q2b_change_by_age_admission.csv",
             "Query 3a": "q3a_stay_labs_meds_by_admission_discharge.csv",
             "Query 4a": "q4a_a1c_tested_by_age_admission.csv",
             "Query 6": "q6_a1c_first_visit.csv"}
    for label, sql in statements(SQL / "04_analysis.sql"):
        rows = con.execute(sql).fetchall()
        if label in saved:
            same_table(rows, read_csv(RESULTS / saved[label]), f"{label} vs {saved[label]}")
        elif label in ("Query 1b", "Query 3b", "Query 4b"):
            check(rows[0][0] == TOTAL_VISITS, f"{label} total check returns 101,766")
        elif label == "Query 2a":
            counts = {r[0]: r[1:] for r in rows}
            check(counts["Ch"][0] == 47011 and counts["Ch"][1] == 5558
                  and counts["No"][0] == 54755 and counts["No"][1] == 5799,
                  "Query 2a: 47,011 changed (5,558 readmitted), 54,755 unchanged (5,799)")
        elif label == "Query 5":
            check(len(rows) > 0 and all(r is not None for r in rows[0]), "Query 5 runs and returns rows")
    return con


def check_dashboard():
    print("2. Dashboard data (results/dashboard_data.csv)")
    cube = read_csv(RESULTS / "dashboard_data.csv")
    total = sum(int(r["visits"]) for r in cube)
    readm = sum(int(r["readmitted_within_30"]) for r in cube)
    tested = sum(int(r["visits"]) for r in cube if r["a1c_tested"] == "Yes")
    changed = sum(int(r["visits"]) for r in cube if r["medicine_changed"] == "Yes")
    check((total, readm, tested, changed) == (TOTAL_VISITS, TOTAL_READMITTED, 17018, 47011),
          "totals: 101,766 visits, 11,357 readmitted, 17,018 A1C tested, 47,011 changed")

    g = defaultdict(lambda: defaultdict(int))
    for r in cube:
        k = (r["age_group"], r["admission_type_label"])
        g[k]["visits"] += int(r["visits"])
        g[k]["readm"] += int(r["readmitted_within_30"])
        g[k]["a1c"] += int(r["visits"]) * (r["a1c_tested"] == "Yes")
        g[k]["changed"] += int(r["visits"]) * (r["medicine_changed"] == "Yes")
    q1 = read_csv(RESULTS / "q1_readmission_by_age_admission.csv")
    q4 = read_csv(RESULTS / "q4a_a1c_tested_by_age_admission.csv")
    q2 = read_csv(RESULTS / "q2b_change_by_age_admission.csv")
    check(len(g) == len(q1) and all(
        g[(r["age_group"], r["admission_type_label"])]["visits"] == int(r["total_visits"]) and
        g[(r["age_group"], r["admission_type_label"])]["readm"] == int(r["readmitted_within_30"])
        for r in q1), "grouped by age and admission type, it reproduces Q1 exactly")
    check(all(g[(r["age_group"], r["admission_type_label"])]["a1c"] == int(r["a1c_tested_visits"])
              for r in q4), "it reproduces Q4a A1C-tested counts exactly")
    check(all(g[(r["age_group"], r["admission_type_label"])]["changed"] == int(r["changed_visits"])
              for r in q2), "it reproduces Q2b changed-visit counts exactly")


def check_adjusted():
    print("3. Adjusted medicine-change analysis")
    with open(ROOT / "data/raw/diabetic_data.csv", newline="") as f:
        raw = [r for r in csv.DictReader(f) if r["discharge_disposition_id"] not in EXCLUDE_DISCHARGE]
    def rate(rows):
        return round(100 * sum(r["readmitted"] == "<30" for r in rows) / len(rows), 2)
    changed = [r for r in raw if r["change"] == "Ch"]
    unchanged = [r for r in raw if r["change"] != "Ch"]
    on_meds_unchanged = [r for r in unchanged if r["diabetesMed"] == "Yes"]

    table = {r["model"].split(".")[0]: r for r in read_csv(RESULTS / "q2_adjusted_medicine_change.csv")}
    a = table["A"]
    check(int(a["visits"]) == len(raw) == 99343, "model A uses 99,343 visits (death/hospice excluded)")
    check(float(a["rate_changed_pct"]) == rate(changed) and float(a["rate_unchanged_pct"]) == rate(unchanged),
          f"model A rates match a direct count ({rate(changed)}% vs {rate(unchanged)}%)")
    check(float(table["A1"]["rate_unchanged_pct"]) == rate(on_meds_unchanged),
          f"model A1 unchanged-on-medicine rate matches a direct count ({rate(on_meds_unchanged)}%)")
    check(all(float(r["ci_low"]) <= float(r["odds_ratio"]) <= float(r["ci_high"]) for r in table.values()),
          "every odds ratio lies inside its 95% confidence interval")
    check(int(table["C2"]["visits"]) == len({r["patient_nbr"] for r in raw}),
          "model C2 has one visit per patient")
    by_age = read_csv(RESULTS / "q2_adjusted_by_age.csv")
    check(sum(int(r["visits"]) for r in by_age) == len(raw), "by-age results cover all 99,343 visits")


def main():
    check_sql()
    check_dashboard()
    check_adjusted()
    print()
    if failures:
        print(f"{len(failures)} check(s) failed.")
        sys.exit(1)
    print("All checks passed.")


if __name__ == "__main__":
    main()
