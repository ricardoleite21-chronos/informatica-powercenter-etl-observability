# Runbook | Sustentação de ETL

Escopo: simulação de uma janela diária em BRT (UTC−03:00) com workflows fictícios.
A entrada operacional é um snapshot normalizado, não uma consulta viva ao
PowerCenter. Todos os horários e nomes são inventados.

| Evento | Critério | Ação recomendada |
|---|---|---|
| LATE_START | início ausente após limite ou início após limite | conferir agendamento e status no monitor |
| LATE_FINISH | execução aberta depois do SLA, ou fim posterior ao SLA | checar progresso e gargalos |
| PREDECESSOR_PENDING | não iniciado/em espera e predecessor não bem-sucedido | conferir dependência, condições e responsáveis |
| WORKFLOW_FAILED | status FAILED | coletar erro da sessão, abrir incidente |
| DURATION_ANOMALY | duração > 1,5 × mediana de pelo menos 3 durações positivas de sucessos anteriores | comparar volumes, leituras/escritas e recursos |
| UNKNOWN_STATUS | ausência de evidência confiável | validar fonte e cobertura de monitoramento |

Alerta crítico: falha. Aviso: demais eventos. Nenhum evento: OK no snapshot.
Limiar de igualdade não gera atraso. Uma execução pode ter mais de um evento.
Em UNKNOWN, não inferimos atraso nem sucesso. Predecessor pendente é pista
operacional, não confirmação de causa raiz.

## N1 / N2 / N3

1. N1 identifica pasta, workflow, run ID, etapa, janela e impacto conhecido.
2. N1 consulta Workflow Monitor e logs com acesso somente leitura e registra
   evidência; ausência de execução visível não comprova falha.
3. Se houver atraso, conferir status dos predecessores declarados, agendamento
   e bloqueios. Conferir timestamps no fuso da fonte.
4. N2 investiga erro específico, histórico de volume, conexões, origem/destino,
   cache e recursos. N3 trata mudança estrutural, configuração ou serviço.
5. Reinício, alteração de agenda e reprocessamento exigem autorização, análise
   de idempotência, impacto e confirmação de que não há instância concorrente.
   Este laboratório não emite comandos de mutação nem integra credenciais.

## Exemplo de comunicação

> Alerta — atraso na conclusão de wf_LAB_FACT_ASSESSMENTS. A execução estava
> RUNNING no snapshot das 05h30, com janela prevista até 04h00. A duração de
> 208 minutos supera a mediana histórica fictícia de 80 minutos.
> Impacto potencial: wf_LAB_KPI_ACADEMIC ainda não iniciado. A causa raiz
> não está confirmada. Ação: validar sessão ativa, volume, log e dependência.

## Exportação para observabilidade

A CLI gera `alerts.jsonl` com um objeto por linha e atributos de status,
severidade, SLA, duração, mediana, amostra histórica, predecessores e data
de observação. Pode alimentar um pipeline de ingestão de logs em ambiente
autorizado (por exemplo ELK). Não há conector Elastic instalado, integração
real, retenção, deduplicação por janela ou cálculo de disponibilidade/SLO.

Sugestões de painel: status por workflow, duração versus mediana, eventos
por tipo, fluxos em espera e alertas críticos. Para histórico, modelar o
identificador composto por repositório/pasta/workflow/run_id/data planejada.
