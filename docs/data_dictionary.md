# Data dictionary

**Source:** `data/raw/diabetic_data.csv` from the [UCI Machine Learning Repository](https://archive.ics.uci.edu/dataset/296/diabetes+130-us+hospitals+for+years+1999-2008) (CC BY 4.0). It has 101,766 rows and 50 columns.
**Grain:** one row per inpatient visit. Patients can appear in several rows: there are 71,518 distinct patients.
**Missing values:** marked `?` in the source. See the [cleaning log](cleaning_log.md) for how each is handled.
**Code labels:** `data/raw/IDS_mapping.csv`, split into the lookup tables in `data/processed/`.

## Identifiers and demographics

| # | Column | Type | Description | Values |
|---|---|---|---|---|
| 1 | `encounter_id` | Identifier | Unique visit identifier | Unique per row |
| 2 | `patient_nbr` | Identifier | Patient identifier; repeats across a patient's visits | 71,518 patients |
| 3 | `race` | Categorical | Race group | Caucasian, AfricanAmerican, Hispanic, Asian, Other; `?` for 2.2% |
| 4 | `gender` | Categorical | Gender | Female, Male, Unknown/Invalid (3 rows) |
| 5 | `age` | Ordinal | Age band; `[70-80)` means 70 up to but not including 80 | `[0-10)` to `[90-100)` |
| 6 | `weight` | Ordinal | Weight band in pounds | 96.9% missing; excluded |

## Admission and discharge

| # | Column | Type | Description | Values |
|---|---|---|---|---|
| 7 | `admission_type_id` | Coded | Admission type, for example emergency, urgent or elective | 8 codes |
| 8 | `discharge_disposition_id` | Coded | Discharge destination, for example home, nursing facility or expired | 26 codes in use (30 defined) |
| 9 | `admission_source_id` | Coded | Admission source, for example emergency room or physician referral | 17 codes in use (25 defined) |
| 10 | `time_in_hospital` | Integer | Length of stay in days | 1–14 |
| 11 | `payer_code` | Categorical | Payer code; the codes are not defined in the source | 17 codes; `?` for 39.6% |
| 12 | `medical_specialty` | Categorical | Specialty of the admitting physician | 72 specialties; `?` for 49.1% |

## Utilisation during and before the visit

| # | Column | Type | Description | Values |
|---|---|---|---|---|
| 13 | `num_lab_procedures` | Integer | Lab tests performed during the visit | 1–132 |
| 14 | `num_procedures` | Integer | Non-lab procedures performed during the visit | 0–6 |
| 15 | `num_medications` | Integer | Distinct medicines administered during the visit | 1–81 |
| 16 | `number_outpatient` | Integer | Outpatient visits in the year before the visit | Count |
| 17 | `number_emergency` | Integer | Emergency visits in the year before the visit | Count |
| 18 | `number_inpatient` | Integer | Inpatient stays in the year before the visit | Count |

## Diagnoses

| # | Column | Type | Description | Values |
|---|---|---|---|---|
| 19 | `diag_1` | Coded (ICD-9) | Primary diagnosis, first three digits of the ICD-9 code | 716 distinct codes |
| 20 | `diag_2` | Coded (ICD-9) | Secondary diagnosis | 748 distinct codes |
| 21 | `diag_3` | Coded (ICD-9) | Additional secondary diagnosis | 789 distinct codes* |
| 22 | `number_diagnoses` | Integer | Diagnoses recorded for the visit | 1–16 |

\* The UCI documentation lists 954 distinct values for `diag_3`; the published file contains 789, plus the missing-value marker.

## Test results

| # | Column | Type | Description | Values |
|---|---|---|---|---|
| 23 | `max_glu_serum` | Ordinal | Highest serum glucose result | `None` (not tested), `Norm`, `>200`, `>300` |
| 24 | `A1Cresult` | Ordinal | A1C result | `None` (not tested), `Norm` (<7%), `>7` (7–8%), `>8` (>8%) |

## Diabetes medicines (columns 25–47)
Each column records whether a drug was prescribed and whether its dose changed during the visit:
- `No`: not prescribed
- `Steady`: dose unchanged
- `Up`: dose increased
- `Down`: dose decreased

The columns have no missing values.

| Columns | Drugs |
|---|---|
| 25–29 | metformin, repaglinide, nateglinide, chlorpropamide, glimepiride |
| 30–34 | acetohexamide, glipizide, glyburide, tolbutamide, pioglitazone |
| 35–39 | rosiglitazone, acarbose, miglitol, troglitazone, tolazamide |
| 40–42 | examide, citoglipton, insulin |
| 43–47 | glyburide-metformin, glipizide-metformin, glimepiride-pioglitazone, metformin-rosiglitazone, metformin-pioglitazone |

`examide` and `citoglipton` are `No` in every row, and are excluded from modelling. Several others (for example acetohexamide, tolbutamide, troglitazone and the combination drugs) are almost always `No`.

## Summary flags and outcome

| # | Column | Type | Description | Values |
|---|---|---|---|---|
| 48 | `change` | Binary | Any change in diabetes medicine (dose or drug) during the visit | `Ch`, `No` |
| 49 | `diabetesMed` | Binary | Any diabetes medicine prescribed | `Yes`, `No` |
| 50 | `readmitted` | Categorical (outcome) | Readmission after discharge | `<30` (within 30 days: 11,357), `>30` (35,545), `NO` (54,864) |

The project's outcome is `readmitted = '<30'`. The UCI documentation writes the third value as `No`; the file uses `NO`.
