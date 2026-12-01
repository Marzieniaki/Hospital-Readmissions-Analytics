-- Build the cleaned table: adds readable labels and replaces '?' with 'Unknown'.
-- Original columns are kept. Re-running drops and rebuilds diabetic_clean.

DROP TABLE IF EXISTS diabetic_clean;

CREATE TABLE diabetic_clean AS
SELECT
  d.*,
  CASE WHEN TRIM(a.description) = 'NULL' THEN 'Unknown' ELSE TRIM(a.description) END AS admission_type_label,
  CASE WHEN TRIM(dc.description) = 'NULL' THEN 'Unknown' ELSE TRIM(dc.description) END AS discharge_label,
  CASE WHEN TRIM(s.description) = 'NULL' THEN 'Unknown' ELSE TRIM(s.description) END AS admission_source_label,
  CASE WHEN d.race = '?' THEN 'Unknown' ELSE d.race END AS race_clean,
  CASE WHEN d.payer_code = '?' THEN 'Unknown' ELSE d.payer_code END AS payer_clean,
  CASE WHEN d.medical_specialty = '?' THEN 'Unknown' ELSE d.medical_specialty END AS specialty_clean,
  CASE WHEN d.diag_1 = '?' THEN 'Unknown' ELSE d.diag_1 END AS diag1_clean,
  CASE WHEN d.diag_2 = '?' THEN 'Unknown' ELSE d.diag_2 END AS diag2_clean,
  CASE WHEN d.diag_3 = '?' THEN 'Unknown' ELSE d.diag_3 END AS diag3_clean
FROM diabetic_data d
LEFT JOIN map_admission_type a ON d.admission_type_id = a.admission_type_id
LEFT JOIN map_discharge dc ON d.discharge_disposition_id = dc.discharge_disposition_id
LEFT JOIN map_source s ON d.admission_source_id = s.admission_source_id;
