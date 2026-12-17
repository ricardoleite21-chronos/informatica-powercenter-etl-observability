-- Carga de referência (resultados previamente classificados pelo ETL local).
-- Execute UMA VEZ, após oracle_lab.sql, em schema de laboratório vazio.
-- Esta carga NÃO substitui a execução nativa dos mappings PowerCenter.

INSERT ALL
 INTO lab_dim_student VALUES (1,'S001','Aluno Alfa')
 INTO lab_dim_student VALUES (2,'S002','Aluno Beta')
 INTO lab_dim_student VALUES (3,'S003','Aluno Gama')
 INTO lab_dim_student VALUES (4,'S004','Aluno Delta')
SELECT 1 FROM dual;

INSERT ALL
 INTO lab_dim_course VALUES (1,'C01','Engenharia de Dados')
 INTO lab_dim_course VALUES (2,'C02','Análise de Dados')
 INTO lab_dim_course VALUES (3,'C03','Computação')
SELECT 1 FROM dual;

INSERT ALL
 INTO lab_fact_assessment VALUES ('A001',1,1,85,'APPROVED')
 INTO lab_fact_assessment VALUES ('A002',2,1,70,'APPROVED')
 INTO lab_fact_assessment VALUES ('A003',3,1,49,'REVIEW')
 INTO lab_fact_assessment VALUES ('A004',1,2,93,'APPROVED')
 INTO lab_fact_assessment VALUES ('A005',4,2,60,'APPROVED')
SELECT 1 FROM dual;

INSERT ALL
 INTO lab_reject_assessment VALUES (7,'A006','INVALID_SCORE')
 INTO lab_reject_assessment VALUES (8,'A007','UNKNOWN_STUDENT')
 INTO lab_reject_assessment VALUES (9,'A008','UNKNOWN_COURSE')
 INTO lab_reject_assessment VALUES (10,'A002','DUPLICATE_ID')
 INTO lab_reject_assessment VALUES (11,'A009','INVALID_SCORE')
 INTO lab_reject_assessment VALUES (12,'A010','INVALID_SCORE')
SELECT 1 FROM dual;

INSERT INTO lab_approved_aux
SELECT assessment_id, score FROM lab_fact_assessment WHERE result='APPROVED';
