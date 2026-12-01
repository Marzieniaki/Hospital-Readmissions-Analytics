# Star schema design

One central fact table holds one row per hospital visit. Four lookup tables (dimensions) hold the descriptions.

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
- Each visit is stored once, and descriptions are stored once, so labels don't repeat across 101,766 rows.
- Repeat visits by one patient are easy to link through patient_nbr, which the readmission questions need.
- Medicine columns (25 to 47) are kept in the fact table for now. They can move to a separate table later if needed.

## Notes
- Age is stored per visit, because it can change between visits.
- Diagnosis codes (diag_1 to diag_3) are not in the diagram yet. Add a dim_diagnosis table if you need them.
