# Informatica PowerCenter — ETL & Observability Lab

![PowerCenter](https://img.shields.io/badge/Informatica-PowerCenter-F05A28?style=for-the-badge)
![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![SQL](https://img.shields.io/badge/SQLite-ETL%20local-003B57?style=for-the-badge&logo=sqlite&logoColor=white)
![Oracle](https://img.shields.io/badge/Oracle%2021c-SQL%20validated-F80000?style=for-the-badge&logo=oracle&logoColor=white)
![XML](https://img.shields.io/badge/XML-Metadata-285C82?style=for-the-badge)
[![CI](https://github.com/ricardoleite21-chronos/informatica-powercenter-etl-observability/actions/workflows/ci.yml/badge.svg)](https://github.com/ricardoleite21-chronos/informatica-powercenter-etl-observability/actions/workflows/ci.yml)
[![Tests](https://img.shields.io/badge/Testes-34%2F34-198754)](examples/validation-2026-12-30.txt)
[![Coverage](https://img.shields.io/badge/Cobertura-100%25-198754)](examples/validation-2026-12-30.txt)
![License](https://img.shields.io/badge/License-MIT-059669?style=for-the-badge)
[![MindLuster](https://img.shields.io/badge/MindLuster-Certificado%2027h-0078A8?style=for-the-badge)](docs/certificado-mindluster.png)

**Laboratório autoral de Engenharia de Dados e Sustentação ETL**, inspirado no curso
Informatica PowerCenter da MindLuster e na prática profissional de monitoramento,
diagnóstico de workflows e documentação operacional.

O projeto utiliza um cenário educacional fictício para demonstrar carga dimensional,
qualidade de dados, análise de metadados e gestão de SLA. A implementação local é
executável **sem licença PowerCenter**; o guia documenta sua reprodução no cliente
oficial. Não há conexão a sistemas corporativos, credenciais ou dados reais.

**Autor:** Ricardo Oliveira Junqueira Leite

[Certificado](#certificado-de-conclusão) · [Conteúdo programático](docs/01-course-map.md) · [Guia PowerCenter](docs/02-powercenter-guide.md) · [Runbook](docs/03-runbook.md) · [Validação](docs/04-validation.md) · [Referências](docs/05-references.md)

## Formação

| Informação | Descrição |
|---|---|
| Curso | Informatica PowerCenter |
| Instituição | MindLuster |
| Conteúdo em vídeo | Edureka |
| Carga horária | 27 horas / 21 aulas |
| Conclusão | 07/11/2025 |
| Contexto acadêmico informado | PowerCenter 10.4.1 |
| Contexto profissional informado | PowerCenter 10.5.2 |
| Página oficial | [MindLuster](https://www.mindluster.com/certificate/4164/Informatica-PowerCenter-video) |

Certificado de conclusão de curso, não certificação do fabricante. Consulte o
[mapa de rastreabilidade](docs/01-course-map.md) para a relação entre aulas e entregáveis.

## Certificado de conclusão

Certificado de conclusão do curso **Informatica PowerCenter**, emitido pela
MindLuster em **7 de novembro de 2025**, com carga horária de **27 horas**.

| Informação | Descrição |
|---|---|
| Titular | Ricardo Oliveira Junqueira Leite |
| Instituição | MindLuster |
| Início do curso | 06/09/2025 |
| Conclusão | 07/11/2025 |
| Carga horária | 27 horas |
| Código constante no certificado | `3df1ab19` |

[![Certificado de conclusão do curso Informatica PowerCenter — MindLuster](docs/certificado-mindluster.png)](docs/certificado-mindluster.png)

[Abrir imagem original](docs/certificado-mindluster.webp) · [Consultar certificado no portal da MindLuster](https://www.mindluster.com/certified/check)

A imagem é a cópia fornecida pelo titular. Trata-se de um certificado de
conclusão de curso da MindLuster, não de uma certificação oficial do fabricante
Informatica. A conferência de autenticidade pode ser feita no portal da emissora.

## Arquitetura

```mermaid
flowchart LR
    A[CSV sintético] --> B[ETL local Python]
    B --> C[(SQLite DW)]
    B --> D[Rejeições e auditoria]
    C --> E[Indicadores acadêmicos]
    F[XML de metadados] --> G[Inventário e grafo]
    H[Snapshot operacional] --> I[SLA e dependências]
    I --> J[JSONL de alertas]
    E --> K[Relatório HTML]
    G --> K
    I --> K
```

- **ETL:** dimensões SCD1, substituição transacional do snapshot de fatos, classificação de notas, rejeições justificadas e reconciliação.
- **Metadados:** leitura de exports XML POWERMART, contagem de mapeamentos e transformações, sessões, tarefas, links e detecção de ciclos/links pendentes.
- **Observabilidade:** atraso de início e fim, falha, status desconhecido, predecessores pendentes e desvio de duração sobre a mediana histórica.
- **Operação:** runbook N1/N2/N3, escalonamento, exportação de alertas em JSON/JSONL e relatório.
- **Qualidade:** testes automatizados, rollback, idempotência do snapshot, CI preparada no GitHub Actions.

## Estrutura

| Caminho | Conteúdo |
|---|---|
| [pwc_lab/](pwc_lab/) | ETL, inventário, monitoramento, CLI e relatório |
| [data/](data/) | CSVs fictícios de alunos, cursos e avaliações |
| [fixtures/](fixtures/) | Snapshot operacional e XML sintético não importável |
| [sql/](sql/) | Schema SQLite, DDL Oracle validado, carga de referência e consultas de verificação |
| [tests/](tests/) | Testes automatizados com unittest |
| [examples/](examples/) | Saídas da demonstração e relatório HTML |
| [docs/](docs/) | Ementa, guia de reprodução, runbook, avaliação e fontes |
| [.github/workflows/](.github/workflows/) | Workflow de CI |

## Executar

Requisitos: Python 3.10+ (biblioteca padrão, sem dependências externas).
Clone o repositório publicado ou extraia o ZIP e execute a partir da raiz.

```bash
python -m pwc_lab demo --output output
python -m unittest discover -s tests -v
```

Abra `output/report.html` no navegador. A demonstração cria um banco local
`output/lab.db`, que fica fora do versionamento, e escreve resultados JSON e JSONL.

### Comandos específicos

```bash
python -m pwc_lab etl --data data --db output/lab.db
python -m pwc_lab inspect fixtures/powermart_example.xml --output output/metadata.json
python -m pwc_lab monitor fixtures/monitor_snapshot.json --output output/alerts.json
```

O comando inspect também aceita uma pasta (XMLs pesquisados recursivamente).
Use apenas exports com autorização; o parser retorna nomes de objetos, que
podem ser sensíveis. Não publica credenciais, atributos de conexão nem
expressões SQL, mas não substitui anonimização e revisão de segurança.

## Resultados do cenário demonstrativo

| Controle | Resultado |
|---|---:|
| Linhas recebidas | 11 |
| Avaliações aceitas | 5 |
| Rejeições | 6 |
| Cursos cadastrados | 3 |
| Workflows simulados no snapshot | 7 |
| Workflows simulados com alerta | 4 |

| Curso | Avaliações | Nota média | Aprovação |
|---|---:|---:|---:|
| Engenharia de Dados | 3 | 68,00 | 66,67% |
| Análise de Dados | 2 | 76,50 | 100% |
| Computação | 0 | — | — |

Os valores são resultados reais do ETL local sobre dados fictícios.
O quadro operacional é uma simulação independente; não representa a duração
da execução local nem disponibilidade de um ambiente real. Veja
[relatório gerado](examples/report.html) e [amostra JSONL](examples/alerts.jsonl).

## Validação de execução

| Camada | Status | Evidência |
|---|---|---|
| Python/SQLite | Concluído | 34/34 testes locais aprovados; 100% cobertura de instruções (293/293) |
| Oracle Database 21c XE | Concluído (modelo SQL e carga de referência) | [Resultado Oracle](https://dbfiddle.uk/-SFfA2Nx) |
| PowerCenter nativo | Aguardando ambiente autorizado | [Protocolo de aceite](docs/07-powercenter-acceptance.md) |

Em 16/12/2026, o DDL, a carga de referência e os indicadores foram
executados com sucesso em Oracle 21c XE versão 21.3.0.0.0. A consulta
confirmou 5 aceitos, 6 rejeitados e 4 aprovados, com 22 constraints habilitadas.
Consulte [evidência e instruções de reprodução](docs/06-oracle-evidence.md).
A carga Oracle usa registros já classificados; o ETL de referência continua
sendo Python/SQLite. A validação Oracle não equivale à execução de workflows
no PowerCenter.

## Relação com o PowerCenter

| Conceito | Demonstração local / guia |
|---|---|
| Source Qualifier | leitura das fontes |
| Expression | normalização, validação e regra de aprovação |
| Filter e Router | classificação, rotas de aceitos/rejeitados e publicação de aprovados |
| Lookup e Joiner | busca de chaves e junção por curso |
| Sequence Generator | chaves substitutas estáveis |
| Update Strategy | atualização SCD1 |
| Aggregator | indicadores agrupados por curso |
| Workflow Monitor | análise operacional com dados simulados |

Filter auxiliar e operação equivalente ao Joiner no guia são propostas
didáticas; a CLI local não executa transformações proprietárias.
O guia explica como criar objetos em PowerCenter com acesso autorizado.
A fixture XML serve somente à análise estrutural: **não importar no Designer**.

## Segurança, limites e licença

- Sem credenciais, logs, documentos, XMLs ou informações internas de empresas. O certificado pessoal fornecido pelo autor é o único documento de identificação acadêmica incluído.
- Os repositórios educacionais consultados são creditados em [Referências](docs/05-references.md).
  Seus arquivos não foram redistribuídos, pois os ZIPs não traziam licença.
- Testes locais realizados em Python 3.12, com [evidência de 30/12/2026](examples/validation-2026-12-30.txt). CI 3.10/3.12 restaurada com limiar de 100% de cobertura; execução remota pendente. PowerCenter licenciado e Oracle nativo não foram reexecutados nesta revisão.
- Modelo Oracle 21c validado via db<>fiddle com dados sintéticos; o pipeline Python não se conecta ao Oracle.
- A execução nativa no PowerCenter ainda requer ambiente licenciado e autorizado.
- MIT para os arquivos autorais deste projeto. Os snippets SQL submetidos ao db<>fiddle também foram disponibilizados sob os termos CC0 da plataforma. Consulte [LICENSE](LICENSE) e [evidência Oracle](docs/06-oracle-evidence.md).

---
*Projeto educacional independente, sem associação comercial com Informatica, MindLuster ou empregadores.*
