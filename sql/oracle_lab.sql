-- Modelo Oracle para schema de laboratório vazio.
-- DDL validado em Oracle Database 21c XE (16/12/2026).
-- Não usar em produção; evidências em docs/06-oracle-evidence.md.
CREATE TABLE lab_dim_student (
    student_key NUMBER(19) PRIMARY KEY,
    student_id VARCHAR2(20) NOT NULL UNIQUE,
    student_name VARCHAR2(120) NOT NULL
);

CREATE TABLE lab_dim_course (
    course_key NUMBER(19) PRIMARY KEY,
    course_id VARCHAR2(20) NOT NULL UNIQUE,
    course_name VARCHAR2(120) NOT NULL
);

CREATE TABLE lab_fact_assessment (
    assessment_id VARCHAR2(20) PRIMARY KEY,
    student_key NUMBER(19) NOT NULL REFERENCES lab_dim_student(student_key),
    course_key NUMBER(19) NOT NULL REFERENCES lab_dim_course(course_key),
    score NUMBER(3) NOT NULL CHECK (score BETWEEN 0 AND 100),
    result VARCHAR2(10) NOT NULL CHECK (result IN ('APPROVED', 'REVIEW'))
);

CREATE TABLE lab_reject_assessment (
    row_no NUMBER(19) PRIMARY KEY,
    assessment_id VARCHAR2(20),
    reason VARCHAR2(40) NOT NULL
);

CREATE TABLE lab_approved_aux (
    assessment_id VARCHAR2(20) PRIMARY KEY,
    score NUMBER(3) NOT NULL CHECK (score BETWEEN 60 AND 100)
);

CREATE OR REPLACE VIEW lab_vw_course_metrics AS
SELECT c.course_id, c.course_name, COUNT(f.assessment_id) AS assessments,
       ROUND(AVG(f.score), 2) AS avg_score,
       SUM(CASE WHEN f.result = 'APPROVED' THEN 1 ELSE 0 END) AS approvals,
       ROUND(100 * SUM(CASE WHEN f.result = 'APPROVED' THEN 1 ELSE 0 END) /
             NULLIF(COUNT(f.assessment_id), 0), 2) AS approval_pct
FROM lab_dim_course c
LEFT JOIN lab_fact_assessment f ON f.course_key = c.course_key
GROUP BY c.course_id, c.course_name;
