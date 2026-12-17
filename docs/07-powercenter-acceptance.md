# Protocolo de aceite — execução nativa PowerCenter

**Status:** aguardando ambiente autorizado. Esta página é um protocolo de
teste, não um laudo de execução. A leitura de XML e o teste Oracle não
comprovam execução nativa.

## Pré-requisitos

- Ambiente de desenvolvimento/homologação licenciado PowerCenter 10.4.1 ou
  10.5.2, sem uso de dados ou objetos de produção.
- Repository Service e Integration Service acessíveis; pasta de laboratório;
  acesso mínimo autorizado a Designer, Workflow Manager e Workflow Monitor.
- Schema relacional de teste vazio, fontes sintéticas de `data/` e acesso do
  Integration Service aos arquivos. Usar `sql/oracle_lab.sql` para criar
  objetos; NÃO executar `oracle_seed.sql` antes da carga nativa.
- Construir os mappings e sessões conforme o [guia](02-powercenter-guide.md).
  O XML de fixture é ilustrativo e não pode ser importado.

## Casos e critérios

| ID | Procedimento | Resultado esperado |
|---|---|---|
| PWC-01 | Validar mappings no Designer | sem erro de validação |
| PWC-02 | Validar workflow e conexões autorizadas | workflow válido |
| PWC-03 | Executar carga dimensão aluno | 4 alunos |
| PWC-04 | Executar carga dimensão curso | 3 cursos |
| PWC-05 | Executar sessão de avaliação e rejeição | 11 registros lidos, 5 aceitos, 6 rejeitados |
| PWC-06 | Executar filtro de aprovados | 4 registros |
| PWC-07 | Consultar view/indicadores | C01: 3/68/66,67%; C02: 2/76,5/100%; C03: 0/NULL/NULL |
| PWC-08 | Conferir status e session logs no Monitor | tarefas e workflow bem-sucedidos |
| PWC-09 | Exportar e sanitizar evidências próprias | nenhuma credencial ou dado corporativo |
| PWC-10 | Se habilitado, executar cenário de falha controlada em lab isolado | diagnóstico documentado, sem alterar produção |

A falha controlada é opcional: a publicação não exige alterar conexões
ou serviços de um ambiente compartilhado.

## Evidência a preencher somente após executar

- Versão PowerCenter e tipo de ambiente:
- Data/hora e fuso:
- Identificador do workflow fictício:
- Status de cada sessão:
- Total lido/gravado/rejeitado:
- Resultado das consultas de conferência:
- Evidência sanitizada (captura/log sem dados sensíveis):
- Casos aprovados, falhos ou não executados:
- Responsável pela validação:

Apenas após PWC-01 a PWC-09 terem sido comprovados, alterar o status de
execução nativa para concluído. Não usar logs de terceiros como evidência.

Referência oficial: [PowerCenter Workflow Basics Guide 10.5](https://docs.informatica.com/content/dam/source/GUID-7/GUID-7D547585-D0CF-4692-9CB1-9AEF344711E5/36/en/PC_105_WorkflowBasicsGuide_en.pdf).
