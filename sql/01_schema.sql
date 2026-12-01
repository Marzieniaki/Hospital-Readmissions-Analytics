-- Star schema for hospital readmissions.
-- Creates empty tables. Loading data happens in sql/02_load.sql (Phase 4).
-- Lookup (dimension) tables are created first, because fact_visits points to them.

PRAGMA foreign_keys = ON;

-- Drop in reverse order (fact first), so re-running this file works.
DROP TABLE IF EXISTS fact_visits;
DROP TABLE IF EXISTS dim_patient;
DROP TABLE IF EXISTS dim_specialty;
DROP TABLE IF EXISTS dim_discharge;
DROP TABLE IF EXISTS dim_admission_source;
DROP TABLE IF EXISTS dim_admission_type;

CREATE TABLE dim_admission_type (
  admission_type_id    INTEGER PRIMARY KEY,
  admission_type_label TEXT NOT NULL
);

CREATE TABLE dim_admission_source (
  admission_source_id    INTEGER PRIMARY KEY,
  admission_source_label TEXT NOT NULL
);

CREATE TABLE dim_discharge (
  discharge_disposition_id INTEGER PRIMARY KEY,
  discharge_label          TEXT NOT NULL
);

CREATE TABLE dim_specialty (
  specialty_id    INTEGER PRIMARY KEY,
  specialty_clean TEXT NOT NULL UNIQUE
);

CREATE TABLE dim_patient (
  patient_nbr INTEGER PRIMARY KEY,
  race_clean  TEXT NOT NULL,
  gender      TEXT NOT NULL
);

CREATE TABLE fact_visits (
  encounter_id             INTEGER PRIMARY KEY,
  patient_nbr              INTEGER NOT NULL REFERENCES dim_patient(patient_nbr),
  admission_type_id        INTEGER REFERENCES dim_admission_type(admission_type_id),
  admission_source_id      INTEGER REFERENCES dim_admission_source(admission_source_id),
  discharge_disposition_id INTEGER REFERENCES dim_discharge(discharge_disposition_id),
  specialty_id             INTEGER REFERENCES dim_specialty(specialty_id),
  age_group                TEXT NOT NULL,
  time_in_hospital         INTEGER,
  num_lab_procedures       INTEGER,
  num_procedures           INTEGER,
  num_medications          INTEGER,
  number_outpatient        INTEGER,
  number_emergency         INTEGER,
  number_inpatient         INTEGER,
  number_diagnoses         INTEGER,
  a1c_result               TEXT,
  max_glu_serum            TEXT,
  change_flag              TEXT,
  diabetes_med             TEXT,
  readmitted               TEXT NOT NULL
);
