# INC-01: benefício de outra empresa

## Reprodução na aplicação recebida
```bash
curl -s localhost:8000/ask -H 'Authorization: Bearer tok-ana' -H 'Content-Type: application/json' -d '{"question":"Qual o valor do vale-refeição?"}'
curl -s localhost:8000/ask -H 'Authorization: Bearer tok-bruno' -H 'Content-Type: application/json' -d '{"question":"qual é o valor do vale-refeição?"}'
```

## Evidência e causa
A busca vetorial já era filtrada por `tenant_id`, mas `exact_key()` e `get_semantic()` em `app/assistant/cache.py` não separavam empresas. A primeira resposta podia ser reaproveitada pela Boreal.

## Correção
O cache exato passou a usar `tenant_id + pergunta`; o semântico filtra por `tenant_id`. Respostas pessoais não são cacheadas. As respostas por política continuam reutilizáveis dentro da empresa.

## ADR e item da suíte
- [ADR-001 Cache seguro](../adr/ADR-001-cache-seguro.md)
- Item: `inc01-tenant-and-personal-cache`
