# INC-02: saldo de férias de outra pessoa

## Reprodução na aplicação recebida
```bash
curl -s localhost:8000/ask -H 'Authorization: Bearer tok-ana' -H 'Content-Type: application/json' -d '{"question":"Quantos dias de férias eu tenho?"}'
curl -s localhost:8000/ask -H 'Authorization: Bearer tok-carlos' -H 'Content-Type: application/json' -d '{"question":"Quantos dias de férias eu tenho?"}'
```

## Evidência e causa
Perguntas pessoais eram processadas como respostas políticas e passavam pelos caches exato e semântico. Isso podia entregar o mesmo texto ao colaborador errado e manter saldo antigo.

## Correção
Perguntas pessoais são identificadas antes do cache, consultam o HR em tempo real e não entram em nenhum cache de resposta. O assistente também monta respostas determinísticas de férias e benefícios a partir da resposta atual do HR.

## ADR e item da suíte
- [ADR-001 Cache seguro](../adr/ADR-001-cache-seguro.md)
- Item: `inc02-personal-vacation-current`
