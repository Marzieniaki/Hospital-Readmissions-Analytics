"""Predict 30-day readmission, compare models, rank features, and test a reduced model.

Run from the project root (after: pip3 install pandas scikit-learn):
    python3 model/readmission_model.py

What it does
1. Prepares the visit data (excludes visits that end in death or hospice, groups
   diagnosis codes, drops constant columns).
2. Holds out 20% of patients as a final test set that is never used for tuning
   or feature selection.
3. Compares three models on the remaining 80% with 5-fold cross-validation,
   split by patient: logistic regression, random forest, gradient boosting.
4. Ranks features for the best model with permutation importance, computed on
   the validation folds only (so importance is not measured on training data).
5. Retrains the best model on the top 3, 4, and 5 features and compares it with
   the full model, using cross-validation and the held-out test set.

Outputs (results/):
    model_comparison.csv, model_feature_importance.csv
"""
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, average_precision_score, balanced_accuracy_score,
                             precision_score, recall_score, roc_auc_score)
from sklearn.model_selection import GroupShuffleSplit, StratifiedGroupKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "raw" / "diabetic_data.csv"
RESULTS = ROOT / "results"
SEED = 42
N_FOLDS = 5

# Discharge codes for death or hospice: these patients cannot be readmitted.
EXCLUDE_DISCHARGE = {"11", "13", "14", "19", "20", "21"}
AGE_INDEX = {f"[{lo}-{lo + 10})": i for i, lo in enumerate(range(0, 100, 10))}

NUMERIC = ["time_in_hospital", "num_lab_procedures", "num_procedures", "num_medications",
           "number_outpatient", "number_emergency", "number_inpatient", "number_diagnoses",
           "age_index"]
MEDICINES = ["metformin", "repaglinide", "nateglinide", "chlorpropamide", "glimepiride",
             "acetohexamide", "glipizide", "glyburide", "tolbutamide", "pioglitazone",
             "rosiglitazone", "acarbose", "miglitol", "troglitazone", "tolazamide", "insulin",
             "glyburide-metformin", "glipizide-metformin", "glimepiride-pioglitazone",
             "metformin-rosiglitazone", "metformin-pioglitazone"]
CATEGORICAL = (["race", "gender", "admission_type_id", "discharge_disposition_id",
                "admission_source_id", "payer_code", "medical_specialty", "A1Cresult",
                "max_glu_serum", "change", "diabetesMed", "diag_1_group", "diag_2_group",
                "diag_3_group"] + MEDICINES)
ALL_FEATURES = NUMERIC + CATEGORICAL


def icd9_group(code):
    """Group an ICD-9 code into broad disease categories."""
    if code in ("?", ""):
        return "Unknown"
    if code[0] in "VE":
        return "Other"
    value = float(code)
    if 250 <= value < 251:
        return "Diabetes"
    if 390 <= value <= 459 or value == 785:
        return "Circulatory"
    if 460 <= value <= 519 or value == 786:
        return "Respiratory"
    if 520 <= value <= 579 or value == 787:
        return "Digestive"
    if 580 <= value <= 629 or value == 788:
        return "Genitourinary"
    if 710 <= value <= 739:
        return "Musculoskeletal"
    if 800 <= value <= 999:
        return "Injury"
    if 140 <= value <= 239:
        return "Neoplasms"
    return "Other"


def load():
    df = pd.read_csv(DATA, dtype=str, keep_default_na=False)
    n_all = len(df)
    df = df[~df["discharge_disposition_id"].isin(EXCLUDE_DISCHARGE)].copy()
    print(f"Visits: {n_all:,}; excluded death/hospice: {n_all - len(df):,}; used: {len(df):,}")
    df = df.replace("?", "Unknown")
    for i in (1, 2, 3):
        df[f"diag_{i}_group"] = df[f"diag_{i}"].map(lambda c: icd9_group("?" if c == "Unknown" else c))
    df["age_index"] = df["age"].map(AGE_INDEX).astype(float)
    for col in NUMERIC:
        df[col] = pd.to_numeric(df[col])
    df["target"] = (df["readmitted"] == "<30").astype(int)
    return df.reset_index(drop=True)


def make_model(name, numeric, categorical):
    pre = ColumnTransformer([
        ("num", StandardScaler(), numeric),
        ("cat", OneHotEncoder(handle_unknown="infrequent_if_exist", min_frequency=100,
                              sparse_output=False), categorical),
    ])
    if name == "Logistic regression":
        clf = LogisticRegression(max_iter=3000, class_weight="balanced", C=0.1)
    elif name == "Random forest":
        clf = RandomForestClassifier(n_estimators=200, min_samples_leaf=20, max_depth=12,
                                     class_weight="balanced_subsample", n_jobs=-1,
                                     random_state=SEED)
    else:
        clf = HistGradientBoostingClassifier(max_depth=4, learning_rate=0.05, max_iter=200,
                                             class_weight="balanced", random_state=SEED)
    return Pipeline([("pre", pre), ("clf", clf)])


def split_columns(features):
    return [f for f in features if f in NUMERIC], [f for f in features if f in CATEGORICAL]


def metrics(y, proba):
    pred = (proba >= 0.5).astype(int)
    return {"roc_auc": roc_auc_score(y, proba),
            "pr_auc": average_precision_score(y, proba),
            "recall": recall_score(y, pred),
            "precision": precision_score(y, pred, zero_division=0),
            "balanced_accuracy": balanced_accuracy_score(y, pred),
            "accuracy": accuracy_score(y, pred)}


def cross_validate(name, features, X, y, groups, folds):
    num, cat = split_columns(features)
    rows = []
    for train, val in folds:
        model = make_model(name, num, cat).fit(X.iloc[train][features], y.iloc[train])
        rows.append(metrics(y.iloc[val], model.predict_proba(X.iloc[val][features])[:, 1]))
    return pd.DataFrame(rows)


def summarize(label, n_features, cv, holdout=None):
    row = {"model": label, "n_features": n_features}
    for m in ["roc_auc", "pr_auc", "recall", "precision", "balanced_accuracy", "accuracy"]:
        row[f"cv_{m}"] = round(cv[m].mean(), 3)
    row["cv_roc_auc_std"] = round(cv["roc_auc"].std(), 3)
    row["holdout_roc_auc"] = round(holdout["roc_auc"], 3) if holdout else ""
    row["holdout_recall"] = round(holdout["recall"], 3) if holdout else ""
    row["holdout_precision"] = round(holdout["precision"], 3) if holdout else ""
    row["holdout_accuracy"] = round(holdout["accuracy"], 3) if holdout else ""
    return row


def main():
    df = load()
    X, y, groups = df[ALL_FEATURES], df["target"], df["patient_nbr"]
    print(f"Readmitted within 30 days: {y.mean():.2%}. "
          f"Accuracy of always predicting 'no': {1 - y.mean():.2%}")

    # Final held-out test set, split by patient
    dev_idx, test_idx = next(GroupShuffleSplit(1, test_size=0.2, random_state=SEED)
                             .split(X, y, groups))
    X_dev, y_dev, g_dev = X.iloc[dev_idx].reset_index(drop=True), y.iloc[dev_idx].reset_index(drop=True), groups.iloc[dev_idx].reset_index(drop=True)
    X_test, y_test = X.iloc[test_idx].reset_index(drop=True), y.iloc[test_idx].reset_index(drop=True)
    print(f"Development: {len(y_dev):,} visits; held-out test: {len(y_test):,} visits")

    folds = list(StratifiedGroupKFold(N_FOLDS, shuffle=True, random_state=SEED).split(X_dev, y_dev, g_dev))
    table = [{"model": "Always predict 'no readmission'", "n_features": 0,
              "cv_roc_auc": 0.5, "cv_accuracy": round(1 - y.mean(), 3)}]

    # Step 1: compare algorithms with all features
    results = {}
    for name in ["Logistic regression", "Random forest", "Gradient boosting"]:
        cv = cross_validate(name, ALL_FEATURES, X_dev, y_dev, g_dev, folds)
        results[name] = cv
        num, cat = split_columns(ALL_FEATURES)
        final = make_model(name, num, cat).fit(X_dev, y_dev)
        hold = metrics(y_test, final.predict_proba(X_test)[:, 1])
        table.append(summarize(f"{name} (all features)", len(ALL_FEATURES), cv, hold))
        print(f"{name}: CV AUC {cv['roc_auc'].mean():.3f} +/- {cv['roc_auc'].std():.3f}, "
              f"holdout AUC {hold['roc_auc']:.3f}")
    best = max(results, key=lambda n: results[n]["roc_auc"].mean())
    print("Best model by cross-validated AUC:", best)

    # Step 2: permutation importance on validation folds only
    num, cat = split_columns(ALL_FEATURES)
    imps = []
    for train, val in folds:
        model = make_model(best, num, cat).fit(X_dev.iloc[train], y_dev.iloc[train])
        r = permutation_importance(model, X_dev.iloc[val], y_dev.iloc[val], scoring="roc_auc",
                                   n_repeats=3, random_state=SEED, n_jobs=1)
        imps.append(r.importances_mean)
    imp = pd.DataFrame({"feature": ALL_FEATURES, "auc_drop_when_shuffled": np.mean(imps, axis=0),
                        "std_across_folds": np.std(imps, axis=0)})
    imp = imp.sort_values("auc_drop_when_shuffled", ascending=False).reset_index(drop=True)
    imp.round(4).to_csv(RESULTS / "model_feature_importance.csv", index=False)
    print("\nTop 10 features (drop in AUC when the feature is shuffled):")
    print(imp.head(10).round(4).to_string(index=False))

    # Step 3: reduced models
    for k in (5, 4, 3):
        top = imp["feature"].head(k).tolist()
        cv = cross_validate(best, top, X_dev, y_dev, g_dev, folds)
        n, c = split_columns(top)
        final = make_model(best, n, c).fit(X_dev[top], y_dev)
        hold = metrics(y_test, final.predict_proba(X_test[top])[:, 1])
        table.append(summarize(f"{best} (top {k}: {', '.join(top)})", k, cv, hold))
        print(f"Top {k}: CV AUC {cv['roc_auc'].mean():.3f}, holdout AUC {hold['roc_auc']:.3f}")

    out = pd.DataFrame(table)
    out.to_csv(RESULTS / "model_comparison.csv", index=False)
    print("\n", out.to_string(index=False))


if __name__ == "__main__":
    main()
