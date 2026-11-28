# ADR-005: captura e redação da telemetria

Nível: solução

## Incidente
INC-06.

## Contexto
O suporte precisa investigar prompts, mas DPO e auditoria não podem encontrar CPF ou salário no Jaeger.

## Opções consideradas
- Exportar diretamente ao Jaeger sem conteúdo.
- Capturar tudo em todos os ambientes.
- Captura condicional na aplicação e redação final no Collector.

## Decisão
Em `production`, pergunta, prompt e resposta não são atributos. Em `development`, prompt e respostas são capturados com redação. O Collector usa uma segunda camada de regex antes do export para Jaeger.

## Evidência
Item `inc06-no-pii-in-traces`.
