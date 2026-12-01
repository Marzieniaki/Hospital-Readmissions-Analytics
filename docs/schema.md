# Star schema design

## What this design decides

The design splits the **columns** of the raw data across tables. It does **not** change the number of rows. Every visit is kept, including repeat visits by the same patient.

Each table has one **grain**, which means what one row represents:

| Table | One row represents | Expected rows |
|---|---|---|
| fact_visits | one hospital visit | 101,766 |
| dim_patient | one patient | 71,518 |
| dim_specialty | one medical specialty | about 73 |
| dim_admission_type | one admission type code | 8 |
| dim_admission_source | one admission source code | 25 |
| dim_discharge | one discharge code | 30 |

A patient with 40 visits has 40 rows in `fact_visits` and one row in `dim_patient`. The two tables connect through `patient_nbr`.

## Which columns go where

- **Patient details** (race, gender) describe the person. They are stored once, in `dim_patient`.
- **Visit details** (length of stay, tests, medicines, readmission) describe one visit. They are stored in `fact_visits`, one row per visit.
- **Age** is stored in `fact_visits`, because it is recorded per visit and can change between visits.
- **Code labels** (admission type, source, discharge) are stored once in their lookup tables. `fact_visits` keeps only the code, and the lookup table gives the label.

## Fact table: fact_visits (one row per visit)
- encounter_id (primary key)
- patient_nbr (links to dim_patient)
- admission_type_id, admission_source_id, discharge_disposition_id (link to their dimension tables)
- specialty_id (links to dim_specialty)
- age_group
- Measures: time_in_hospital, num_lab_procedures, num_procedures, num_medications, number_outpatient, number_emergency, number_inpatient, number_diagnoses
- Test results and medicine changes: a1c_result, max_glu_serum, change, diabetesMed
- Target: readmitted

## Dimension tables
- dim_patient: patient_nbr (key), race_clean, gender
- dim_admission_type: admission_type_id (key), admission_type_label
- dim_admission_source: admission_source_id (key), admission_source_label
- dim_discharge: discharge_disposition_id (key), discharge_label
- dim_specialty: specialty_id (key), specialty_clean

## Why this design
- Each visit is one row in `fact_visits`, so no visits are lost.
- Each patient's details are stored once in `dim_patient`, so race and gender are not repeated on every visit.
- Each code label is stored once in its lookup table, so labels are not repeated across 101,766 rows.
- Repeat visits by one patient stay linked through `patient_nbr`, which the readmission questions need.
- Medicine columns (25 to 47) are kept in the fact table for now. They can move to a separate table later if needed.

## Notes
- Age is stored per visit, because it can change between visits.
- Diagnosis codes (diag_1 to diag_3) are not in the diagram yet. Add a dim_diagnosis table if you need them.
