# INC-03: benefício revogado continua sendo oferecido

## Reprodução na aplicação recebida
```bash
curl -s -X DELETE localhost:8000/admin/documents/auxilio-academia -H 'Authorization: Bearer tok-rh-estrela'
curl -s localhost:8000/ask -H 'Authorization: Bearer tok-carlos' -H 'Content-Type: application/json' -d '{"question":"Qual o valor do auxílio academia?"}'
```

## Evidência e causa
`reindex()` não removia chunks órfãos de documentos revogados e não invalidava os caches derivados. Uma resposta já gravada podia continuar citando o documento antigo.

## Correção
A revogação remove o documento e seus chunks e limpa os caches do tenant. Publicação ou alteração limpa os caches e reindexa substituindo os chunks do documento. O cache semântico também valida se suas fontes ainda aparecem no retrieval atual.

## ADR e item da suíte
- [ADR-002 Invalidação de derivados](../adr/ADR-002-invalida-derivados.md)
- Item: `inc03-document-revoke-and-reindex`
