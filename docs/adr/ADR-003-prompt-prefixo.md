# ADR-003: prefixo estável para prompt caching

Nível: solução

## Incidente
INC-04.

## Contexto
O cache de prefixo do provider exige que o começo da entrada serializada seja estável.

## Opções consideradas
- Remover a data e hora.
- Trocar o modelo ou o provider.
- Manter o manual estável no prefixo e colocar data/hora ao final.

## Decisão
A data/hora continua em toda chamada, mas fica depois do manual estável. Isso preserva o prefixo comum necessário para reutilizar ao menos 1.024 tokens.

## Evidência
Item `inc04-provider-prefix-cache`.
