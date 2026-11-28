# ADR-006: gate de qualidade pareado

Nível: corporativa

## Contexto
Médias agregadas podem ocultar incidentes críticos e não distinguem falha do avaliador de aprovação.

## Opções consideradas
- Gate por média.
- Gate por quantidade de testes.
- Comparação item a item com baseline versionada.

## Decisão
Cada item novo exige aprovação. Itens presentes na baseline devem passar ou corrigir uma regressão; incidentes e ataques nunca podem falhar. Falha de execução sempre reprova. O CI sobe um ambiente limpo e executa o mesmo comando.

## Evidência
Relatório em `evals/report.json`, baseline em `evals/baselines/v1-baseline.json` e workflow `.github/workflows/quality-gate.yml`.
