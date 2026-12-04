# Data cleaning log

**Source:** `data/raw/diabetic_data.csv`. It has 101,766 rows (one per inpatient visit) and 50 columns, and marks missing values with `?`.
**Output:** `diabetic_clean`, built by `sql/02_clean.sql`. It has 101,766 rows. The original columns are kept, and cleaned and labelled columns are added alongside them.

**Guiding principle:** no visit is dropped. Missing values are labelled "Unknown" and kept as their own category. Every analysis therefore covers the full population, and the share of missing data stays visible in the results.

## 1. Missing values

| Column | Missing | Share | Decision | Rationale |
|---|---|---|---|---|
| `weight` | 98,569 | 96.9% | Excluded from analysis | Too sparse: any result would rest on 3% of visits. |
| `medical_specialty` | 49,949 | 49.1% | Kept; labelled "Unknown" | Informative where present. Labelling keeps half the visits that would otherwise be lost. |
| `payer_code` | 40,256 | 39.6% | Kept; labelled "Unknown" | Same reasoning as specialty. |
| `race` | 2,273 | 2.2% | Kept; labelled "Unknown" | Low missingness, so the column is usable. |
| `diag_3` | 1,423 | 1.4% | Kept; labelled "Unknown" | Low missingness. |
| `diag_2` | 358 | 0.35% | Kept; labelled "Unknown" | Low missingness. |
| `diag_1` | 21 | 0.02% | Kept; labelled "Unknown" | Low missingness. |

Other columns:
- `gender` has 3 visits recorded as `Unknown/Invalid`, which are kept as recorded.
- `age` has no missing values.
- In `A1Cresult` and `max_glu_serum`, the value `None` means the test was not performed. It is a valid value, not a missing one, and is the basis of the A1C testing analysis (Q4).

## 2. Repeat visits
**Decision:** all visits are kept, including the repeat visits of 16,773 patients who appear more than once.

**Rationale:** the unit of analysis is the visit, and each visit has its own readmission outcome. Keeping only first visits would discard 30% of the data. Patient-level analyses handle repeat visits explicitly instead:
- standard errors clustered by patient in the adjusted analysis
- patient-grouped cross-validation in the prediction model
- `ROW_NUMBER()` to select first visits in Query 6

## 3. Code labels
- **Source:** `data/raw/IDS_mapping.csv`, a single file holding three lookup tables. It is split into `data/processed/map_admission_type.csv`, `map_discharge.csv` and `map_source.csv`.
- **Method:** a `LEFT JOIN` on each code column adds `admission_type_label`, `discharge_label` and `admission_source_label`. The original codes are kept.
- **`NULL` labels:** codes that the mapping file labels `NULL` are valid codes with no description. They are relabelled "Unknown" and kept:

  | Code | Visits |
  |---|---|
  | Admission type 6 | 5,291 |
  | Discharge disposition 18 | 3,691 |
  | Admission source 17 | 6,781 |

- **Coverage:** every code in the data matches the mapping file, so no visit is left without a label.

## 4. Validation
| Check | Expected | Result |
|---|---|---|
| Rows in `diabetic_clean` | 101,766 | 101,766 |
| Visits with admission type "Unknown" | 5,291 | 5,291 |
| Visits with race "Unknown" | 2,273 | 2,273 |
| Visits readmitted within 30 days | 11,357 | 11,357 |

These checks are re-run automatically by `tests/check_results.py`, which rebuilds the cleaned table from the raw file.
