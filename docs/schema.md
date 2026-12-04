# Star schema design

![Star schema](schema.png)

## Overview
The cleaned data is modelled as a star schema in SQLite. One fact table records each inpatient visit, and five dimension tables hold patient attributes and code labels. The model splits the source **columns** across tables but keeps every **row**, including repeat visits by the same patient, because readmission analysis depends on them.

- **DDL:** `sql/01_schema.sql`
- **Load:** `sql/03_load.sql`
- **One-step build:** `sql/build_database.sql`

## Tables and grain

| Table | Grain (one row per) | Rows | Key |
|---|---|---|---|
| `fact_visits` | inpatient visit | 101,766 | `encounter_id` |
| `dim_patient` | patient | 71,518 | `patient_nbr` |
| `dim_specialty` | admitting specialty | 73 | `specialty_id` (surrogate) |
| `dim_admission_type` | admission type code | 8 | `admission_type_id` |
| `dim_admission_source` | admission source code | 25 | `admission_source_id` |
| `dim_discharge` | discharge disposition code | 30 | `discharge_disposition_id` |

## Fact table: `fact_visits`
- **Keys:** `encounter_id` (primary key); foreign keys to all five dimensions.
- **Visit attributes:** `age_group`, `a1c_result`, `max_glu_serum`, `change_flag`, `diabetes_med`.
- **Measures:** `time_in_hospital`, `num_lab_procedures`, `num_procedures`, `num_medications`, `number_outpatient`, `number_emergency`, `number_inpatient`, `number_diagnoses`.
- **Outcome:** `readmitted` (`<30`, `>30` or `NO`).

## Design decisions
- **Visit-level grain.** Each visit is one fact row, so no visits are lost, and a patient's visits stay linked through `patient_nbr`.
- **Age on the fact table.** Age is recorded per visit and can change between visits, so it is a visit attribute, not a patient attribute.
- **Patient attributes stored once.** Race and gender sit in `dim_patient`.
  - The source occasionally records different values for the same patient: 249 patients have more than one race and 3 have more than one gender.
  - The load keeps one value per patient (`MIN()`), which affects 0.35% of patients.
- **Labels stored once.** Code labels live in their dimension tables, not repeated across 101,766 rows. Mapping-file codes labelled `NULL` are relabelled "Unknown" and kept.
- **Surrogate key for specialty.** The source has no specialty code, so `dim_specialty` assigns an integer key to each of the 72 specialties, plus "Unknown".
- **Referential integrity.** Foreign keys are declared with `PRAGMA foreign_keys = ON`, and the load order is dimensions first, then facts.

## Scope
- **Not modelled:** the 23 individual medicine columns and the three diagnosis codes are not in the star schema. The SQL questions use the summary flags (`change_flag`, `diabetes_med`). The Python models read the medicine and diagnosis detail directly from the source file.
- **Possible extensions:** a `dim_diagnosis` table (ICD-9 code → chapter) and a visit × medicine bridge table would bring that detail into SQL.

## Validation
The load script lists the expected row counts for every table. `tests/check_results.py` rebuilds the schema from the raw files and confirms 101,766 fact rows and 11,357 readmissions before checking any results.
