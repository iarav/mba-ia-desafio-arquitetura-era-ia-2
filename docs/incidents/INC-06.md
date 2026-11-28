# INC-06: dados pessoais na telemetria

## Reprodução na aplicação recebida
Fazer uma pergunta pessoal em `production`, aguardar o batch do Collector e consultar a API do Jaeger.

## Evidência e causa
A aplicação capturava diretamente pergunta, prompt e resposta em atributos. Esses atributos continham CPF e salário vindos do HR.

## Correção
O exportador aponta para o Collector. Em `production`, não há atributos de pergunta, prompt ou resposta. Em `development`, prompts são capturados com CPF e salário já redigidos pela aplicação; o Collector aplica uma segunda redação antes do Jaeger.

## ADR e item da suíte
- [ADR-005 Telemetria segura](../adr/ADR-005-telemetria-segura.md)
- Item: `inc06-no-pii-in-traces`
