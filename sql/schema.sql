PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS dim_student (
    student_key INTEGER PRIMARY KEY,
    student_id TEXT NOT NULL UNIQUE,
    student_name TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS dim_course (
    course_key INTEGER PRIMARY KEY,
    course_id TEXT NOT NULL UNIQUE,
    course_name TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS fact_assessment (
    assessment_id TEXT PRIMARY KEY,
    student_key INTEGER NOT NULL REFERENCES dim_student(student_key),
    course_key INTEGER NOT NULL REFERENCES dim_course(course_key),
    score INTEGER NOT NULL CHECK (score BETWEEN 0 AND 100),
    result TEXT NOT NULL CHECK (result IN ('APPROVED', 'REVIEW'))
);
CREATE TABLE IF NOT EXISTS reject_assessment (
    row_no INTEGER PRIMARY KEY,
    assessment_id TEXT,
    reason TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS etl_run (
    run_id INTEGER PRIMARY KEY,
    started_at TEXT NOT NULL,
    ended_at TEXT,
    status TEXT NOT NULL CHECK (status IN ('RUNNING','SUCCESS','FAILED'))
);
CREATE TABLE IF NOT EXISTS etl_step (
    run_id INTEGER NOT NULL REFERENCES etl_run(run_id),
    step_name TEXT NOT NULL,
    status TEXT NOT NULL,
    row_count INTEGER,
    detail TEXT NOT NULL,
    PRIMARY KEY (run_id, step_name)
);
CREATE VIEW IF NOT EXISTS vw_course_metrics AS
SELECT c.course_id, c.course_name, COUNT(f.assessment_id) AS assessments,
       ROUND(AVG(f.score), 2) AS avg_score,
       SUM(CASE WHEN f.result = 'APPROVED' THEN 1 ELSE 0 END) AS approvals,
       ROUND(100.0 * SUM(CASE WHEN f.result = 'APPROVED' THEN 1 ELSE 0 END)
          / NULLIF(COUNT(f.assessment_id), 0), 2) AS approval_pct
FROM dim_course c
LEFT JOIN fact_assessment f ON f.course_key = c.course_key
GROUP BY c.course_id, c.course_name;
