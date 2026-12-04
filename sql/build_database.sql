-- Build the full SQLite database from the raw files in one step.
-- Run from the project root:
--     sqlite3 readmissions.db < sql/build_database.sql
-- Requires the sqlite3 command-line shell, version 3.32 or later (for .import --csv).
-- Re-running is safe: each script drops or clears its own tables first.

DROP TABLE IF EXISTS diabetic_data;
DROP TABLE IF EXISTS map_admission_type;
DROP TABLE IF EXISTS map_discharge;
DROP TABLE IF EXISTS map_source;

.import --csv data/raw/diabetic_data.csv diabetic_data
.import --csv data/processed/map_admission_type.csv map_admission_type
.import --csv data/processed/map_discharge.csv map_discharge
.import --csv data/processed/map_source.csv map_source

-- Order matters: the cleaned table is built before the star schema is created and loaded.
.read sql/02_clean.sql
.read sql/01_schema.sql
.read sql/03_load.sql

SELECT 'fact_visits rows: ' || COUNT(*) || ' (expected 101766)' FROM fact_visits;
