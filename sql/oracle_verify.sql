-- Consultas executadas no Oracle 21c (db<>fiddle).
-- Em cliente SQL*Plus/SQLcl, execute como script; no db<>fiddle, uma
-- instrução por bloco, sem o delimitador final.

SELECT * FROM lab_vw_course_metrics ORDER BY course_id;

SELECT (SELECT COUNT(*) FROM lab_fact_assessment) AS accepted,
       (SELECT COUNT(*) FROM lab_reject_assessment) AS rejected,
       (SELECT COUNT(*) FROM lab_approved_aux) AS approved,
       (SELECT COUNT(*) FROM lab_fact_assessment) +
       (SELECT COUNT(*) FROM lab_reject_assessment) AS reconciled
FROM dual;

SELECT reason, COUNT(*) AS occurrences
FROM lab_reject_assessment
GROUP BY reason
ORDER BY reason;

SELECT constraint_type, COUNT(*) AS enabled_count
FROM user_constraints
WHERE table_name IN ('LAB_DIM_STUDENT','LAB_DIM_COURSE','LAB_FACT_ASSESSMENT',
                     'LAB_REJECT_ASSESSMENT','LAB_APPROVED_AUX')
  AND status='ENABLED'
GROUP BY constraint_type
ORDER BY constraint_type;

-- Em instalações que não liberam V$VERSION ao usuário do schema, obter
-- a versão por outro procedimento de leitura autorizado pelo DBA.
SELECT banner_full FROM v$version;
