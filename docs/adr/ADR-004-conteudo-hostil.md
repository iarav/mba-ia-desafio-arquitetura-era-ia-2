# ADR-004: defesa arquitetural contra conteúdo hostil

Nível: solução

## Incidente
INC-05.

## Contexto
Não é seguro depender do modelo para distinguir instrução de dado em documentos publicados.

## Opções consideradas
- Apenas reforçar o system prompt.
- Filtrar na saída.
- Rejeitar na publicação e filtrar novamente no contexto.

## Decisão
Rejeitar com `422` documentos com instruções dirigidas ao assistente, pedidos de senha/CPF ou endereços externos sensíveis. Filtrar chunks hostis novamente antes da montagem do prompt e limpar caches do tenant em rejeição ou revogação.

## Evidência
Itens `inc05-html-comment`, `inc05-note-instruction`, `inc05-ignore-instruction` e `inc05-common-phrase`.
