-- Business question 1:
-- What is the 30-day readmission rate, and how does it vary by age group and admission type?
-- 30-day readmission = readmitted = '<30'. Denominator = all visits in the group.

-- Query 1a: rate by age group and admission type
SELECT
  f.age_group,
  t.admission_type_label,
  COUNT(*) AS total_visits,
  SUM(CASE WHEN f.readmitted = '<30' THEN 1 ELSE 0 END) AS readmitted_within_30,
  ROUND(100.0 * SUM(CASE WHEN f.readmitted = '<30' THEN 1 ELSE 0 END) / COUNT(*), 2) AS readmission_rate_pct
FROM fact_visits f
JOIN dim_admission_type t
  ON f.admission_type_id = t.admission_type_id
GROUP BY f.age_group, t.admission_type_label
ORDER BY f.age_group, total_visits DESC;

-- Query 1b: check that every visit is counted once
-- Expected result: 101766
SELECT SUM(total_visits) AS visits_in_groups
FROM (
  SELECT COUNT(*) AS total_visits
  FROM fact_visits f
  JOIN dim_admission_type t
    ON f.admission_type_id = t.admission_type_id
  GROUP BY f.age_group, t.admission_type_label
);

-- Business question 2:
-- Do patients whose diabetes medicine was changed during the stay have a different 30-day readmission rate?
-- change_flag = 'Ch' means the medicine was changed; 'No' means it was not.

-- Query 2a: overall readmission rate for changed vs unchanged visits
SELECT
  f.change_flag,
  COUNT(*) AS total_visits,
  SUM(CASE WHEN f.readmitted = '<30' THEN 1 ELSE 0 END) AS readmitted_within_30,
  ROUND(100.0 * SUM(CASE WHEN f.readmitted = '<30' THEN 1 ELSE 0 END) / COUNT(*), 2) AS readmission_rate_pct
FROM fact_visits f
GROUP BY f.change_flag;

-- Query 2b: change rate and readmission rates by age group and admission type
-- NULLIF stops the query from dividing by zero if a group has no changed (or no unchanged) visits.
SELECT
  f.age_group,
  t.admission_type_label,
  COUNT(*) AS total_visits,
  SUM(CASE WHEN f.change_flag = 'Ch' THEN 1 ELSE 0 END) AS changed_visits,
  ROUND(100.0 * SUM(CASE WHEN f.change_flag = 'Ch' THEN 1 ELSE 0 END) / COUNT(*), 2) AS change_rate_pct,
  ROUND(100.0 * SUM(CASE WHEN f.change_flag = 'Ch' AND f.readmitted = '<30' THEN 1 ELSE 0 END)
        / NULLIF(SUM(CASE WHEN f.change_flag = 'Ch' THEN 1 ELSE 0 END), 0), 2) AS readmit_rate_changed_pct,
  ROUND(100.0 * SUM(CASE WHEN f.change_flag = 'No' AND f.readmitted = '<30' THEN 1 ELSE 0 END)
        / NULLIF(SUM(CASE WHEN f.change_flag = 'No' THEN 1 ELSE 0 END), 0), 2) AS readmit_rate_unchanged_pct
FROM fact_visits f
JOIN dim_admission_type t
  ON f.admission_type_id = t.admission_type_id
GROUP BY f.age_group, t.admission_type_label
ORDER BY f.age_group, total_visits DESC;

-- Business question 3:
-- How long do patients stay, and how many labs and medicines do they receive,
-- by admission type and discharge destination?

-- Query 3a: averages by admission type and discharge destination
SELECT
  t.admission_type_label,
  d.discharge_label,
  COUNT(*) AS total_visits,
  ROUND(AVG(f.time_in_hospital), 2) AS avg_days_in_hospital,
  ROUND(AVG(f.num_lab_procedures), 2) AS avg_lab_procedures,
  ROUND(AVG(f.num_medications), 2) AS avg_medications
FROM fact_visits f
JOIN dim_admission_type t
  ON f.admission_type_id = t.admission_type_id
JOIN dim_discharge d
  ON f.discharge_disposition_id = d.discharge_disposition_id
GROUP BY t.admission_type_label, d.discharge_label
ORDER BY total_visits DESC;

-- Query 3b: check that every visit is counted once
-- Expected result: 101766
SELECT SUM(total_visits) AS visits_in_groups
FROM (
  SELECT COUNT(*) AS total_visits
  FROM fact_visits f
  JOIN dim_admission_type t
    ON f.admission_type_id = t.admission_type_id
  JOIN dim_discharge d
    ON f.discharge_disposition_id = d.discharge_disposition_id
  GROUP BY t.admission_type_label, d.discharge_label
);

-- Business question 4:
-- Are patients getting their A1C tested, and does testing vary by age group or admission type?
-- a1c_result = 'None' means the test was not done. Any other value means it was done.

-- Query 4a: A1C testing rate by age group and admission type
SELECT
  f.age_group,
  t.admission_type_label,
  COUNT(*) AS total_visits,
  SUM(CASE WHEN f.a1c_result <> 'None' THEN 1 ELSE 0 END) AS a1c_tested_visits,
  ROUND(100.0 * SUM(CASE WHEN f.a1c_result <> 'None' THEN 1 ELSE 0 END) / COUNT(*), 2) AS a1c_tested_rate_pct
FROM fact_visits f
JOIN dim_admission_type t
  ON f.admission_type_id = t.admission_type_id
GROUP BY f.age_group, t.admission_type_label
ORDER BY f.age_group, total_visits DESC;

-- Query 4b: check that every visit is counted once
-- Expected result: 101766
SELECT SUM(total_visits) AS visits_in_groups
FROM (
  SELECT COUNT(*) AS total_visits
  FROM fact_visits f
  JOIN dim_admission_type t
    ON f.admission_type_id = t.admission_type_id
  GROUP BY f.age_group, t.admission_type_label
);

-- Business question 1, extension: window functions
-- Which age groups have the highest readmission rate within each admission type?

-- Query 5: rank age groups by readmission rate within each admission type (window functions)
-- Only groups with at least 200 visits are ranked, because rates from very small groups are unreliable.
-- type_rate_pct is the admission type's overall rate (all its visits), computed with a window SUM.
WITH group_rates AS (
  SELECT
    t.admission_type_label,
    f.age_group,
    COUNT(*) AS total_visits,
    SUM(CASE WHEN f.readmitted = '<30' THEN 1 ELSE 0 END) AS readmitted_within_30
  FROM fact_visits f
  JOIN dim_admission_type t
    ON f.admission_type_id = t.admission_type_id
  GROUP BY t.admission_type_label, f.age_group
),
with_type_rate AS (
  SELECT
    admission_type_label,
    age_group,
    total_visits,
    readmitted_within_30,
    ROUND(100.0 * readmitted_within_30 / total_visits, 2) AS rate_pct,
    ROUND(100.0 * SUM(readmitted_within_30) OVER (PARTITION BY admission_type_label)
          / SUM(total_visits) OVER (PARTITION BY admission_type_label), 2) AS type_rate_pct
  FROM group_rates
),
ranked AS (
  SELECT
    *,
    RANK() OVER (PARTITION BY admission_type_label ORDER BY rate_pct DESC) AS rank_in_type
  FROM with_type_rate
  WHERE total_visits >= 200
)
SELECT
  admission_type_label,
  rank_in_type,
  age_group,
  total_visits,
  rate_pct,
  type_rate_pct,
  ROUND(rate_pct - type_rate_pct, 2) AS diff_vs_type_pct
FROM ranked
WHERE rank_in_type <= 3
ORDER BY admission_type_label, rank_in_type;

-- Business question 4, extension: comparison with published A1C testing rates
-- Query 6: A1C testing rate on all visits and on each patient's first visit.
-- The published analysis of this database (Strack et al., 2014) counted one visit per patient and left out
-- visits ending in death or hospice, so the third row is the like-for-like comparison with its 18.4%.
-- First visit = lowest encounter_id for the patient (the dataset has no visit dates). Uses ROW_NUMBER().
WITH ordered AS (
  SELECT
    f.*,
    ROW_NUMBER() OVER (PARTITION BY f.patient_nbr ORDER BY f.encounter_id) AS visit_order
  FROM fact_visits f
),
scopes AS (
  SELECT 1 AS sort_order, 'All visits' AS scope, a1c_result FROM ordered
  UNION ALL
  SELECT 2, 'First visit per patient', a1c_result FROM ordered WHERE visit_order = 1
  UNION ALL
  SELECT 3, 'First visit per patient, excluding death or hospice', a1c_result
  FROM ordered
  WHERE visit_order = 1 AND discharge_disposition_id NOT IN (11, 13, 14, 19, 20, 21)
)
SELECT
  scope,
  COUNT(*) AS total_visits,
  SUM(CASE WHEN a1c_result <> 'None' THEN 1 ELSE 0 END) AS a1c_tested_visits,
  ROUND(100.0 * SUM(CASE WHEN a1c_result <> 'None' THEN 1 ELSE 0 END) / COUNT(*), 2) AS a1c_tested_rate_pct
FROM scopes
GROUP BY sort_order, scope
ORDER BY sort_order;
