# Guia de reprodução no Informatica PowerCenter

O laboratório local simula as regras em Python/SQLite. Para demonstrá-las
no PowerCenter 10.4.1/10.5.2 é necessário ambiente licenciado, acesso autorizado,
conexões de laboratório e criação/exportação dos objetos no cliente oficial.
O XML em `fixtures/` é inventário ilustrativo, **não um pacote de importação**.

## 1. Preparação do ambiente

- No Administrator, verificar domínio, nó, Repository Service e Integration Service
  em execução; não alterar serviços sem autorização.
- Criar pasta de laboratório (por exemplo, LAB_EDUCATION) e conexão relacional
  própria no Workflow Manager. Atribuir privilégios mínimos.
- Criar o schema de teste a partir de `sql/oracle_lab.sql` (Oracle opcional,
  DDL validado separadamente em Oracle 21c; consulte a [evidência](06-oracle-evidence.md)).
- Copiar os CSVs fictícios de `data/` para um diretório legível pelo Integration
  Service, mantendo codificação UTF-8, cabeçalho e vírgula.
- No Source Analyzer, definir campos como texto, especialmente score, para que
  linhas inválidas sejam encaminhadas à rejeição antes da conversão numérica.
- No Target Designer, importar as tabelas do schema de laboratório.

## 2. Modelo dimensional e granularidade

Um registro da fato representa uma avaliação identificada por assessment_id.
Cursos e alunos são dimensões SCD tipo 1, com chave natural única e chave
substituta estável. O lote de avaliações é snapshot completo; a implementação
local preserva o último snapshot bem-sucedido por transação SQLite.

```mermaid
erDiagram
    DIM_STUDENT ||--o{ FACT_ASSESSMENT : "student_key"
    DIM_COURSE ||--o{ FACT_ASSESSMENT : "course_key"
    DIM_STUDENT {
        int student_key PK
        string student_id UK
        string student_name
    }
    DIM_COURSE {
        int course_key PK
        string course_id UK
        string course_name
    }
    FACT_ASSESSMENT {
        string assessment_id PK
        int student_key FK
        int course_key FK
        int score
        string result
    }
```

## 3. Catálogo de mapeamentos propostos

| Mapeamento | Transformações | Objetivo |
|---|---|---|
| m_LAB_DIM_STUDENT | Source Qualifier, Expression, Lookup, Router, Sequence Generator, Update Strategy | SCD1 de aluno |
| m_LAB_DIM_COURSE | Source Qualifier, Expression, Lookup, Router, Sequence Generator, Update Strategy | SCD1 de curso |
| m_LAB_FACT_ASSESSMENT | SQ, Expression, Sorter, Lookup, Router, Filter | validar e enriquecer avaliações |
| m_LAB_AGG | Joiner (curso como mestre, outer join preservando cursos), Expression, Aggregator | consolidar indicadores |
| m_LAB_APPROVED | SQ, Filter | avaliações com nota >= 60 |

### Dimensões

1. Ler e normalizar chaves naturais; rejeitar chaves ausentes e detectar
   duplicidades na origem antes de atualizar o destino.
2. Lookup de chave natural no destino; selecionar novos e existentes em grupos
   mutuamente exclusivos no Router.
3. Gerar chave substituta apenas para inserções (Sequence Generator). Inicializar
   a sequência em faixa livre se a tabela já contém registros.
4. Em novos registros, DD_INSERT; em existentes, manter chave substituta e
   atualizar o nome com DD_UPDATE. Configurar sessão Data Driven.
5. Para o laboratório simples, executar carga serial e sem concorrência.

### Fato

1. Numerar a linha de origem, normalizar identificador e validar nota inteira
   de 0 a 100 antes de converter. Registrar o número original de linha.
2. Eliminar duplicidades de assessment_id com regra explícita: vale a primeira
   ocorrência na ordem original, mesmo que inválida. Em um mapping, Sorter por
   assessment_id e número original permite implementar comparação entre
   linhas em Expression, com variável de estado, e restaurar a ordem se preciso.
3. Lookup de aluno e curso pela chave natural, retornando as chaves substitutas.
   Não assumir correspondência quando a chave não for encontrada.
4. Atribuir um motivo único de rejeição na ordem MISSING_ID, DUPLICATE_ID,
   INVALID_SCORE, UNKNOWN_STUDENT e UNKNOWN_COURSE.
5. Router: grupo VALID sem erro para a fato; grupo REJECT com erro para a tabela
   de rejeições. O grupo VALID inclui aprovados e notas em revisão.
6. Expression define APPROVED para score >= 60, REVIEW caso contrário.
   Um Filter separado pode publicar aprovados em saída auxiliar, sem alterar a fato.

### Agregação

Utilizar Joiner com condição course_key e junção que preserve cursos sem
avaliações. Agrupar por curso em Aggregator: contagem de avaliações, média de
score, soma do indicador de aprovação e percentual quando o denominador > 0.
Conferir com `lab_vw_course_metrics`. O fluxo local implementa essa regra via SQL.

## 4. Sessões e workflows

Crie sessões associadas aos mappings e configure reader/writer e conexões
de teste. Use caminhos parametrizados; não inclua senhas no Git.

```mermaid
flowchart LR
    ST[Start] --> DS[s_DIM_STUDENT]
    ST --> DC[s_DIM_COURSE]
    DS --> F[s_FACT]
    DC --> F
    F --> A[s_AGG]
```

Configure condições de sucesso e configure o task de fato para aguardar **ambos**
os predecessores com sucesso (validar comportamento de convergência no cliente).
Não usar workflow real nem desabilitar proteções para testar.

Para recriar snapshot em uma única transação Oracle, a opção recomendada é
staging por batch_id e publicação transacional depois das validações.
Não usar TRUNCATE como substituto do rollback (DDL pode provocar commit
implícito). Este guia não fornece uma implementação transacional Oracle pronta.
O mecanismo de rollback demonstrado automaticamente é o do SQLite.

## 5. Monitoramento e critérios de aceitação

- Validar mappings e workflows no Designer/Workflow Manager.
- No Workflow Monitor, registrar pasta, workflow, instância, status e horários;
  conferir contagens de leitura/escrita e rejeições no session log.
- Comparar os resultados esperados (5 avaliações válidas, 6 rejeições; 11 lidas).
- Inspecionar exports próprios do Designer e Workflow Manager com a CLI,
  mantendo os XMLs de ambiente real fora deste repositório.
- Se necessário, gerar evidências de teste sanitizadas sem nomes de servidor,
  usuários, caminhos internos, SQL sensível ou dados pessoais.

Consulte também o [protocolo de aceite nativo](07-powercenter-acceptance.md)
com os casos e campos de evidência a preencher após a execução autorizada.

## 6. Contexto de arquitetura

Domínio agrupa os serviços; Repository Service controla acesso aos metadados;
Integration Service executa os workflows. Designer define fontes, destinos e
mapeamentos; Workflow Manager organiza sessões e tarefas; Workflow Monitor
acompanha execuções. PowerCenter e IDMC/IICS são produtos distintos.
Para volume elevado, medir a execução antes de alterar cache, partições,
buffers, pushdown ou índices; mudanças dependem da versão, licença e ambiente.
Veja [referências](05-references.md).
