# Avaliação de qualidade e evidências

Validação local executada com Python 3.12.16. Validação SQL adicional executada em Oracle Database 21c XE, versão 21.3.0.0.0, em 16/12/2026.

| Área | Evidência | Resultado |
|---|---|---|
| Testes unitários/integração local | unittest discover (29 casos) | 29 aprovados |
| ETL e reconciliação | 11 = 5 aceitos + 6 rejeitados | aprovado |
| Chaves e integridade | checagem referencial, SCD1, reexecução | aprovado |
| Falha de entrada | rollback e auditoria persistida | aprovado |
| XML sintético | inventário, ciclos, referências, bloqueio de entidades | aprovado |
| Exports de referência (somente leitura) | 33 de 33 arquivos analisados | aprovado para leitura |
| Observabilidade | 7 workflows: 3 OK, 3 avisos, 1 crítico | aprovado |
| Relatório | geração HTML e escape de entradas | aprovado para geração |
| CI | configuração GitHub Actions e etapas | preparado, não executado no GitHub |
| Oracle | 5 tabelas, 1 view, carga de referência, consultas e 22 constraints habilitadas | concluído — modelo SQL e carga de referência |
| PowerCenter | roteiro 10.4.1/10.5.2 e protocolo de aceite | aguardando execução em ambiente licenciado |

## Evidências da versão 1.1

- [Resultado Oracle 21c](https://dbfiddle.uk/-SFfA2Nx).
- [Relatório Oracle e reprodução](06-oracle-evidence.md).
- [Protocolo de aceite PowerCenter](07-powercenter-acceptance.md).

## Verificação de arquivos de referência

- InformaticaPC-master: 11 XMLs lidos; 6 workflows e 10 sessões. Os 5 XMLs
  no diretório de mapeamentos não continham elementos MAPPING (eram metadados
  de outros objetos). Não presumimos que a pasta define o tipo do objeto.
- ETL-Transformations-main: 22 XMLs lidos, 11 mapeamentos, 11 workflows e 11
  sessões detectados.
- Não foram executados workflows ou SQL de terceiros nem validados exports
  contra powrmart.dtd. A leitura confirma a compatibilidade do subconjunto
  de metadados observado, não a importabilidade ou qualidade dos projetos.

## Limitações conhecidas

O ETL local processa snapshots pequenos em memória/SQLite. Não é motor
distribuído, implementação completa de PowerCenter, scheduler ou coletor real.
O analisador não resolve todos os mapplets, worklets aninhados e referências
reutilizáveis, nem calcula dependência lógica de expressões ou impacto real.
O grafo é estrutural; links condicionais não são avaliados.
O monitor usa uma execução planejada por workflow e histórico fornecido na
entrada, sem diferenciar automaticamente múltiplas instâncias por dia.
Para uso real, adicionar catálogo de metadados, ingestão segura, controle de
permissões, históricos completos, regras de alerta específicas e validação
com o time dono dos fluxos.

## Reproduzir

```bash
python -m compileall -q pwc_lab tests
python -m unittest discover -s tests -v
python -m pwc_lab demo --output output
```
