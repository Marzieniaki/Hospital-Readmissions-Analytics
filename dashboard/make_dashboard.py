"""Build the project dashboard image from the saved query results.

Run from the project root:
    python3 dashboard/make_dashboard.py

Reads the CSV results in results/ and writes dashboard/dashboard_summary.png.
Requires: pip install matplotlib
"""
import csv
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "results"
OUT = ROOT / "dashboard" / "dashboard_summary.png"
AGE_ORDER = ["[0-10)", "[10-20)", "[20-30)", "[30-40)", "[40-50)",
             "[50-60)", "[60-70)", "[70-80)", "[80-90)", "[90-100)"]


def read(name):
    with open(RESULTS / name, newline="") as f:
        return list(csv.DictReader(f))


def pct(n, d):
    return 100.0 * n / d if d else 0.0


# Q1: readmission rate by age group (all admission types)
q1 = read("q1_readmission_by_age_admission.csv")
v, r = defaultdict(int), defaultdict(int)
for row in q1:
    v[row["age_group"]] += int(row["total_visits"])
    r[row["age_group"]] += int(row["readmitted_within_30"])
q1_rates = [pct(r[a], v[a]) for a in AGE_ORDER]

# Q2: readmission rate, changed vs unchanged, by age group
q2 = read("q2b_change_by_age_admission.csv")
ch_v, ch_r, un_v, un_r = (defaultdict(float) for _ in range(4))
for row in q2:
    a = row["age_group"]
    total, changed = int(row["total_visits"]), int(row["changed_visits"])
    unchanged = total - changed
    if row["readmit_rate_changed_pct"]:
        ch_v[a] += changed
        ch_r[a] += changed * float(row["readmit_rate_changed_pct"]) / 100
    if row["readmit_rate_unchanged_pct"]:
        un_v[a] += unchanged
        un_r[a] += unchanged * float(row["readmit_rate_unchanged_pct"]) / 100
q2_changed = [pct(ch_r[a], ch_v[a]) for a in AGE_ORDER]
q2_unchanged = [pct(un_r[a], un_v[a]) for a in AGE_ORDER]

# Q3: average days in hospital by discharge destination (largest groups)
q3 = read("q3a_stay_labs_meds_by_admission_discharge.csv")
d_n, d_days = defaultdict(int), defaultdict(float)
for row in q3:
    n = int(row["total_visits"])
    d_n[row["discharge_label"]] += n
    d_days[row["discharge_label"]] += n * float(row["avg_days_in_hospital"])
top = sorted(d_n, key=d_n.get, reverse=True)[:4]
SHORT = {"Discharged to home": "Home",
         "Discharged/transferred to SNF": "Skilled nursing\nfacility (SNF)",
         "Discharged/transferred to home with home health service": "Home with\nhome health",
         "Unknown": "Unknown"}
q3_labels = [SHORT.get(t, t) for t in top]
q3_days = [d_days[t] / d_n[t] for t in top]

# Q4: A1C tested rate by age group
q4 = read("q4a_a1c_tested_by_age_admission.csv")
av, at = defaultdict(int), defaultdict(int)
for row in q4:
    av[row["age_group"]] += int(row["total_visits"])
    at[row["age_group"]] += int(row["a1c_tested_visits"])
q4_rates = [pct(at[a], av[a]) for a in AGE_ORDER]

fig, axes = plt.subplots(2, 2, figsize=(14, 10))
fig.suptitle("30-day readmissions and care in diabetic hospital visits (101,766 visits)",
             fontsize=15, fontweight="bold")

ax = axes[0, 0]
ax.bar(AGE_ORDER, q1_rates, color="#4C72B0")
ax.set_title("Q1: 30-day readmission rate by age group")
ax.set_ylabel("% of visits readmitted within 30 days")
ax.tick_params(axis="x", rotation=45)
for i, val in enumerate(q1_rates):
    ax.text(i, val + 0.2, f"{val:.1f}%", ha="center", fontsize=8)

ax = axes[0, 1]
x = range(len(AGE_ORDER))
ax.bar([i - 0.2 for i in x], q2_changed, width=0.4, label="Medicine changed", color="#DD8452")
ax.bar([i + 0.2 for i in x], q2_unchanged, width=0.4, label="Medicine not changed", color="#55A868")
ax.set_xticks(list(x))
ax.set_xticklabels(AGE_ORDER, rotation=45)
ax.set_title("Q2: readmission rate, medicine changed vs not changed")
ax.set_ylabel("% readmitted within 30 days")
ax.legend()

ax = axes[1, 0]
ax.bar(q3_labels, q3_days, color="#8172B2")
ax.set_title("Q3: average days in hospital by discharge destination")
ax.set_ylabel("Average days")
for i, val in enumerate(q3_days):
    ax.text(i, val + 0.05, f"{val:.1f}", ha="center", fontsize=9)

ax = axes[1, 1]
ax.bar(AGE_ORDER, q4_rates, color="#C44E52")
ax.set_title("Q4: share of visits with an A1C test, by age group")
ax.set_ylabel("% of visits tested")
ax.tick_params(axis="x", rotation=45)
for i, val in enumerate(q4_rates):
    ax.text(i, val + 0.3, f"{val:.1f}%", ha="center", fontsize=8)

fig.text(0.5, 0.005, "Source: UCI Diabetes 130-US hospitals (1999-2008). "
         "Associations only; see docs/results_q1.md to docs/results_q4.md for limits.",
         ha="center", fontsize=9, color="gray")
plt.tight_layout(rect=[0, 0.02, 1, 0.96])
plt.savefig(OUT, dpi=150)
print("saved", OUT)
