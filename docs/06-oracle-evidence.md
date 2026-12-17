# Evidência de execução — Oracle Database 21c

**Data:** 16/12/2026  
**Ambiente:** db<>fiddle, Oracle Database 21c Express Edition, versão 21.3.0.0.0
(conforme consulta `SELECT banner_full FROM v$version`).  
**Resultado:** aprovado para DDL, DML e consultas do modelo de laboratório.

**Evidência interativa reproduzível:** [Execução Oracle 21c](https://dbfiddle.uk/-SFfA2Nx).

O teste utilizou os comandos de `sql/oracle_lab.sql`, `sql/oracle_seed.sql` e
`sql/oracle_verify.sql`, com um comando SQL por bloco do executor. O primeiro
teste com várias instruções no mesmo bloco foi rejeitado pelo executor. A
reexecução separada concluiu os 16 comandos sem erro observado. Apenas SQL
autoral e dados fictícios foram submetidos ao laboratório público, sob os
termos CC0 aplicáveis a esses snippets. O restante do repositório conserva a
licença definida no arquivo LICENSE.

## Objetos e carga

| Controle | Observado |
|---|---:|
| Tabelas criadas | 5 |
| Views criadas | 1 |
| Dimensão alunos | 4 |
| Dimensão cursos | 3 |
| Fato de avaliações | 5 |
| Rejeições | 6 |
| Auxiliar de aprovados | 4 |
| Reconciliação | 11 |

## Indicadores: resultado Oracle versus SQLite

| Curso | Avaliações | Média | Aprovados | % aprovação | Paridade |
|---|---:|---:|---:|---:|---|
| C01 — Engenharia de Dados | 3 | 68 | 2 | 66,67 | OK |
| C02 — Análise de Dados | 2 | 76,5 | 2 | 100 | OK |
| C03 — Computação | 0 | NULL | 0 | NULL | OK |

| Rejeição | Ocorrências observadas |
|---|---:|
| DUPLICATE_ID | 1 |
| INVALID_SCORE | 3 |
| UNKNOWN_COURSE | 1 |
| UNKNOWN_STUDENT | 1 |

## Restrições habilitadas

Consulta ao catálogo `USER_CONSTRAINTS` retornou:

| Tipo | Quantidade |
|---|---:|
| C — checks e NOT NULL | 13 |
| P — primary key | 5 |
| R — foreign key | 2 |
| U — unique | 2 |
| Total | 22 |

A inspeção confirma as restrições habilitadas; não demonstra testes
negativos individuais de cada constraint.

## Reprodução

1. Em Oracle XE/Free ou outro Oracle autorizado, usar um schema de laboratório vazio.
2. Executar `sql/oracle_lab.sql`.
3. Executar `sql/oracle_seed.sql` uma vez.
4. Executar `sql/oracle_verify.sql` e comparar com as tabelas acima.
5. Efetuar COMMIT em ambiente de laboratório se desejar persistir a carga.

No executor web, use individualmente cada comando, sem o ponto e vírgula
final. Não executar os scripts de seed em ambiente produtivo.

## Escopo e limites

Este teste comprovou o modelo relacional, a carga de referência das linhas
já classificadas, a consulta de indicadores, a reconciliação e a presença
das constraints. **Não executou o pipeline Python diretamente contra
Oracle, nem o PowerCenter Integration Service.** A classificação e o
rollback são testados separadamente pelo ETL Python/SQLite.
