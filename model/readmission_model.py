"""30-day readmission model: logistic regression on the diabetic visit data.

Purpose: test whether the visit characteristics in the dataset can predict a
readmission within 30 days, and show which characteristics matter most.

Run from the project root (after: pip3 install pandas scikit-learn):
    python3 model/readmission_model.py

Outputs:
    results/model_metrics.csv
    results/model_top_coefficients.csv

Design choices:
- Target: readmitted == '<30' (1) vs. all other visits (0).
- Split by patient (GroupShuffleSplit on patient_nbr), so one patient's visits
  never appear in both training and test data.
- Class weights are balanced because only about 11% of visits are readmissions.
- Metrics: ROC AUC (ranking quality), plus precision and recall at the default
  0.5 threshold. Accuracy is reported but is misleading on imbalanced data.
"""
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, roc_auc_score, confusion_matrix
from sklearn.model_selection import GroupShuffleSplit
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "raw" / "diabetic_data.csv"
RESULTS = ROOT / "results"
RANDOM_STATE = 42

AGE_ORDER = {f"[{lo}-{lo+10})": i for i, lo in enumerate(range(0, 100, 10))}

NUMERIC = ["time_in_hospital", "num_lab_procedures", "num_procedures", "num_medications",
           "number_outpatient", "number_emergency", "number_inpatient", "number_diagnoses"]
CATEGORICAL = ["race", "gender", "admission_type_id", "discharge_disposition_id",
               "admission_source_id", "A1Cresult", "max_glu_serum", "change",
               "diabetesMed", "insulin", "metformin"]


def load():
    df = pd.read_csv(DATA, dtype=str, keep_default_na=False)
    df = df.replace("?", "Unknown")
    df["age_index"] = df["age"].map(AGE_ORDER).astype(float)
    for col in NUMERIC + ["age_index"]:
        df[col] = pd.to_numeric(df[col])
    df["target"] = (df["readmitted"] == "<30").astype(int)
    return df


def main():
    df = load()
    X = df[NUMERIC + ["age_index"] + CATEGORICAL]
    y = df["target"]
    groups = df["patient_nbr"]

    splitter = GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=RANDOM_STATE)
    train_idx, test_idx = next(splitter.split(X, y, groups))
    X_train, X_test = X.iloc[train_idx], X.iloc[test_idx]
    y_train, y_test = y.iloc[train_idx], y.iloc[test_idx]

    preprocess = ColumnTransformer([
        ("num", StandardScaler(), NUMERIC + ["age_index"]),
        ("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL),
    ])
    model = make_pipeline(
        preprocess,
        LogisticRegression(max_iter=2000, class_weight="balanced", random_state=RANDOM_STATE),
    )
    model.fit(X_train, y_train)

    proba = model.predict_proba(X_test)[:, 1]
    pred = (proba >= 0.5).astype(int)
    auc = roc_auc_score(y_test, proba)
    report = classification_report(y_test, pred, target_names=["Not readmitted <30", "Readmitted <30"],
                                   output_dict=True, zero_division=0)
    cm = confusion_matrix(y_test, pred)

    print(f"Training visits: {len(y_train):,}   Test visits: {len(y_test):,}")
    print(f"Test readmission rate: {y_test.mean():.2%}")
    print(f"ROC AUC: {auc:.3f}")
    print("Confusion matrix (rows = actual, columns = predicted):")
    print(cm)
    print(classification_report(y_test, pred, target_names=["Not readmitted <30", "Readmitted <30"], zero_division=0))

    RESULTS.mkdir(exist_ok=True)
    metrics = pd.DataFrame([{
        "test_visits": len(y_test),
        "test_readmission_rate_pct": round(100 * y_test.mean(), 2),
        "roc_auc": round(auc, 3),
        "precision_readmitted": round(report["Readmitted <30"]["precision"], 3),
        "recall_readmitted": round(report["Readmitted <30"]["recall"], 3),
        "accuracy": round(report["accuracy"], 3),
    }])
    metrics.to_csv(RESULTS / "model_metrics.csv", index=False)

    feature_names = model.named_steps["columntransformer"].get_feature_names_out()
    coefs = model.named_steps["logisticregression"].coef_[0]
    coef_df = pd.DataFrame({"feature": feature_names, "coefficient": coefs})
    coef_df["abs"] = coef_df["coefficient"].abs()
    top = coef_df.sort_values("abs", ascending=False).head(15).drop(columns="abs")
    top["coefficient"] = top["coefficient"].round(3)
    top.to_csv(RESULTS / "model_top_coefficients.csv", index=False)
    print("\nTop 15 coefficients (positive = higher readmission odds):")
    print(top.to_string(index=False))


if __name__ == "__main__":
    main()
