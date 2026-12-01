-- Load the star schema from diabetic_clean and the mapping tables.
-- Run sql/01_schema.sql first. This file clears the tables before loading, so it is safe to re-run.
-- Order matters: lookup tables first, then dim_patient, then fact_visits.

PRAGMA foreign_keys = ON;

-- Clear in reverse order (fact first)
DELETE FROM fact_visits;
DELETE FROM dim_patient;
DELETE FROM dim_specialty;
DELETE FROM dim_discharge;
DELETE FROM dim_admission_source;
DELETE FROM dim_admission_type;

-- 1. Lookup tables (labels from the mapping tables, 'NULL' text replaced with 'Unknown')
INSERT INTO dim_admission_type (admission_type_id, admission_type_label)
SELECT CAST(admission_type_id AS INTEGER),
       CASE WHEN TRIM(description) = 'NULL' THEN 'Unknown' ELSE TRIM(description) END
FROM map_admission_type;

INSERT INTO dim_admission_source (admission_source_id, admission_source_label)
SELECT CAST(admission_source_id AS INTEGER),
       CASE WHEN TRIM(description) = 'NULL' THEN 'Unknown' ELSE TRIM(description) END
FROM map_source;

INSERT INTO dim_discharge (discharge_disposition_id, discharge_label)
SELECT CAST(discharge_disposition_id AS INTEGER),
       CASE WHEN TRIM(description) = 'NULL' THEN 'Unknown' ELSE TRIM(description) END
FROM map_discharge;

-- 2. Specialty: one row per distinct specialty. specialty_id is created automatically.
INSERT INTO dim_specialty (specialty_clean)
SELECT DISTINCT specialty_clean
FROM diabetic_clean
ORDER BY specialty_clean;

-- 3. Patients: one row per patient_nbr
INSERT INTO dim_patient (patient_nbr, race_clean, gender)
SELECT patient_nbr, MIN(race_clean), MIN(gender)
FROM diabetic_clean
GROUP BY patient_nbr;

-- 4. Visits: one row per encounter
INSERT INTO fact_visits (
  encounter_id, patient_nbr, admission_type_id, admission_source_id,
  discharge_disposition_id, specialty_id, age_group,
  time_in_hospital, num_lab_procedures, num_procedures, num_medications,
  number_outpatient, number_emergency, number_inpatient, number_diagnoses,
  a1c_result, max_glu_serum, change_flag, diabetes_med, readmitted
)
SELECT
  c.encounter_id, c.patient_nbr, c.admission_type_id, c.admission_source_id,
  c.discharge_disposition_id, s.specialty_id, c.age,
  c.time_in_hospital, c.num_lab_procedures, c.num_procedures, c.num_medications,
  c.number_outpatient, c.number_emergency, c.number_inpatient, c.number_diagnoses,
  c.A1Cresult, c.max_glu_serum, c."change", c.diabetesMed, c.readmitted
FROM diabetic_clean c
JOIN dim_specialty s ON c.specialty_clean = s.specialty_clean;

-- Checks (expected results in comments)
-- SELECT COUNT(*) FROM dim_admission_type;      -- 8
-- SELECT COUNT(*) FROM dim_admission_source;    -- 25
-- SELECT COUNT(*) FROM dim_discharge;           -- 30
-- SELECT COUNT(*) FROM dim_specialty;           -- about 73
-- SELECT COUNT(*) FROM dim_patient;             -- 71518
-- SELECT COUNT(*) FROM fact_visits;             -- 101766
