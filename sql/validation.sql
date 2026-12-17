-- Consultas para SQLite, também adaptáveis ao Oracle (prefixo lab_).
SELECT COUNT(*) AS accepted FROM fact_assessment;
SELECT reason, COUNT(*) AS occurrences
FROM reject_assessment GROUP BY reason ORDER BY reason;
SELECT * FROM vw_course_metrics ORDER BY course_id;
SELECT assessment_id, COUNT(*) AS occurrences
FROM fact_assessment GROUP BY assessment_id HAVING COUNT(*) > 1;
SELECT run_id, status, started_at, ended_at FROM etl_run ORDER BY run_id;
SELECT run_id, step_name, status, row_count, detail
FROM etl_step ORDER BY run_id, step_name;
