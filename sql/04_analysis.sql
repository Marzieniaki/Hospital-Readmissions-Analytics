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
