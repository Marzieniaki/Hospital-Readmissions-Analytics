"""Test whether the medicine-change association (Q2) holds after adjusting for patient differences.

Run from the project root (after: pip3 install pandas statsmodels):
    python3 model/medicine_change_adjusted.py

Q2 found that visits with a diabetes medicine change were readmitted within 30 days more
often (11.82%) than visits without one (10.59%). Patients whose medicines were changed may
be sicker or more complex, so this script compares the two groups after accounting for
those differences with logistic regression.

What it does
1. Reconciles the raw counts with Q2 (all 101,766 visits) before any modelling.
2. Uses the same visits as the readmission model: visits that end in death or hospice are
   excluded, because those patients cannot be readmitted (99,343 visits).
3. Fits logistic regressions of 30-day readmission on medicine change:
     A. unadjusted
     B. adjusted for demographics and admission details
     C. fully adjusted: B plus severity and care measures (prior visits, stay, labs,
        procedures, medicines, diagnoses, diagnosis group, A1C, glucose, payer, specialty,
        diabetes medicine)
   Standard errors are clustered by patient, because some patients have several visits.
4. Checks: model A on visits on diabetes medicine only, and which single adjustment
   moves the estimate most (each measure added to model B on its own).
5. Sensitivity checks on model C: only visits on diabetes medicine, and only each patient's
   first visit.
6. Tests whether the effect differs by age group (change x age interaction) and reports the
   adjusted odds ratio within each age group.
7. Reports adjusted readmission rates: the average predicted rate if every visit had a
   change and if none had, holding everything else as it was.

Outputs (results/):
    q2_adjusted_medicine_change.csv, q2_adjusted_by_age.csv, q2_adjusted_drivers.csv
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

sys.path.insert(0, str(Path(__file__).resolve().parent))
from readmission_model import DATA, RESULTS, load  # noqa: E402

AGE_ORDER = [f"[{lo}-{lo + 10})" for lo in range(0, 100, 10)]
DEMOGRAPHIC = ["C(age)", "C(gender)", "C(race)", "C(admission_type)", "C(admission_source)",
               "C(discharge)"]
SEVERITY = ["number_inpatient", "number_emergency", "number_outpatient", "time_in_hospital",
            "num_lab_procedures", "num_procedures", "num_medications", "number_diagnoses",
            "C(diag_1_group)", "C(A1Cresult)", "C(max_glu_serum)", "C(payer)", "C(specialty)"]


def reconcile_with_q2():
    """Counts on all visits must match Query 2a before modelling."""
    raw = pd.read_csv(DATA, dtype=str, keep_default_na=False)
    readmitted = raw["readmitted"] == "<30"
    changed = raw["change"] == "Ch"
    counts = {
        "visits": len(raw), "readmitted": int(readmitted.sum()),
        "changed": int(changed.sum()), "changed_readmitted": int((changed & readmitted).sum()),
        "unchanged": int((~changed).sum()),
        "unchanged_readmitted": int((~changed & readmitted).sum()),
    }
    expected = {"visits": 101766, "readmitted": 11357, "changed": 47011,
                "changed_readmitted": 5558, "unchanged": 54755, "unchanged_readmitted": 5799}
    assert counts == expected, f"Counts do not match Q2: {counts}"
    print("Reconciled with Q2: 47,011 changed (5,558 readmitted), "
          "54,755 unchanged (5,799 readmitted).")


def collapse(series, min_count=200, other="Other"):
    """Group rare categories so every level has enough visits to estimate."""
    counts = series.value_counts()
    return series.where(series.map(counts) >= min_count, other)


def prepare():
    df = load()
    df["changed"] = (df["change"] == "Ch").astype(int)
    df["admission_type"] = collapse(df["admission_type_id"])
    df["admission_source"] = collapse(df["admission_source_id"])
    df["discharge"] = collapse(df["discharge_disposition_id"])
    df["payer"] = collapse(df["payer_code"])
    df["specialty"] = collapse(df["medical_specialty"], min_count=1000)
    # Ages under 20 are rare (under 1% of visits); join them so the age terms are stable.
    df["age"] = df["age"].replace({"[0-10)": "[0-20)", "[10-20)": "[0-20)"})
    df["gender"] = collapse(df["gender"], min_count=10, other="Female")
    return df


def fit(formula, data):
    return smf.logit(formula, data=data).fit(
        disp=False, maxiter=200, cov_type="cluster",
        cov_kwds={"groups": pd.factorize(data["patient_nbr"])[0]})


def odds_ratio_row(label, result, data, term="changed"):
    low, high = result.conf_int().loc[term]
    return {
        "model": label, "visits": len(data), "patients": data["patient_nbr"].nunique(),
        "changed_visits": int(data["changed"].sum()),
        "rate_changed_pct": round(100 * data.loc[data["changed"] == 1, "target"].mean(), 2),
        "rate_unchanged_pct": round(100 * data.loc[data["changed"] == 0, "target"].mean(), 2),
        "odds_ratio": round(np.exp(result.params[term]), 3),
        "ci_low": round(np.exp(low), 3), "ci_high": round(np.exp(high), 3),
        "p_value": float(f"{result.pvalues[term]:.2g}"),
    }


def adjusted_rates(result, data):
    """Average predicted readmission rate with change set to 1 and to 0 for every visit."""
    with_change = result.predict(data.assign(changed=1)).mean()
    without_change = result.predict(data.assign(changed=0)).mean()
    return round(100 * with_change, 2), round(100 * without_change, 2)


def main():
    reconcile_with_q2()
    df = prepare()
    print(f"Modelling {len(df):,} visits from {df['patient_nbr'].nunique():,} patients.")

    base = "target ~ changed"
    formula_b = " + ".join([base] + DEMOGRAPHIC)
    formula_c = " + ".join([formula_b] + SEVERITY + ["C(diabetesMed)"])
    formula_on_meds = " + ".join([formula_b] + SEVERITY)

    first_visit = df.sort_values("encounter_id", key=lambda s: s.astype(int))
    first_visit = first_visit.drop_duplicates("patient_nbr").reset_index(drop=True)
    on_meds = df[df["diabetesMed"] == "Yes"].reset_index(drop=True)

    runs = [
        ("A. Unadjusted", base, df),
        ("A1. Unadjusted, visits on diabetes medicine only", base, on_meds),
        ("B. Adjusted for demographics and admission", formula_b, df),
        ("C. Fully adjusted (demographics, admission, severity, care)", formula_c, df),
        ("C1. Fully adjusted, visits on diabetes medicine only", formula_on_meds, on_meds),
        ("C2. Fully adjusted, first visit per patient only", formula_c, first_visit),
    ]
    rows = []
    for label, formula, data in runs:
        result = fit(formula, data)
        row = odds_ratio_row(label, result, data)
        row["adjusted_rate_changed_pct"], row["adjusted_rate_unchanged_pct"] = (
            adjusted_rates(result, data))
        rows.append(row)
        print(f"{label}: OR {row['odds_ratio']} ({row['ci_low']}-{row['ci_high']}), "
              f"p={row['p_value']}; adjusted rates {row['adjusted_rate_changed_pct']}% vs "
              f"{row['adjusted_rate_unchanged_pct']}%")
    table = pd.DataFrame(rows)
    table.to_csv(RESULTS / "q2_adjusted_medicine_change.csv", index=False)

    # Does the change effect differ by age group? Interaction in the fully adjusted model.
    interaction = fit(formula_c.replace("target ~ changed", "target ~ changed * C(age)"), df)
    age_terms = [t for t in interaction.params.index if t.startswith("changed:")]
    wald = interaction.wald_test(" = 0, ".join(age_terms) + " = 0", scalar=True)
    print(f"Change x age interaction: Wald chi2 = {wald.statistic:.2f}, "
          f"df = {len(age_terms)}, p = {wald.pvalue:.3g}")

    age_rows = []
    names = list(interaction.params.index)
    for age in ["[0-20)"] + AGE_ORDER[2:]:
        contrast = np.zeros(len(names))
        contrast[names.index("changed")] = 1
        term = f"changed:C(age)[T.{age}]"
        if term in names:
            contrast[names.index(term)] = 1
        test = interaction.t_test(contrast)
        low, high = test.conf_int()[0]
        subset = df[df["age"] == age]
        age_rows.append({
            "age_group": age, "visits": len(subset),
            "rate_changed_pct": round(100 * subset.loc[subset["changed"] == 1, "target"].mean(), 2),
            "rate_unchanged_pct": round(100 * subset.loc[subset["changed"] == 0, "target"].mean(), 2),
            "adjusted_odds_ratio": round(float(np.exp(test.effect[0])), 3),
            "ci_low": round(float(np.exp(low)), 3), "ci_high": round(float(np.exp(high)), 3),
            "p_value": float(f"{float(test.pvalue):.2g}"),
            "interaction_p_value_all_ages": float(f"{wald.pvalue:.2g}"),
        })
    pd.DataFrame(age_rows).to_csv(RESULTS / "q2_adjusted_by_age.csv", index=False)
    print(pd.DataFrame(age_rows).to_string(index=False))

    # Which adjustment explains the gap? Add each severity or care measure to model B on its own.
    drivers = [{"added_to_model_B": "(none)",
                "odds_ratio": round(float(np.exp(fit(formula_b, df).params["changed"])), 3)}]
    for term in SEVERITY + ["C(diabetesMed)"]:
        odds = np.exp(fit(f"{formula_b} + {term}", df).params["changed"])
        drivers.append({"added_to_model_B": term, "odds_ratio": round(float(odds), 3)})
    drivers = pd.DataFrame(drivers)
    drivers.to_csv(RESULTS / "q2_adjusted_drivers.csv", index=False)
    print(drivers.to_string(index=False))
    print("Saved results/q2_adjusted_medicine_change.csv, q2_adjusted_by_age.csv, "
          "q2_adjusted_drivers.csv")


if __name__ == "__main__":
    main()
