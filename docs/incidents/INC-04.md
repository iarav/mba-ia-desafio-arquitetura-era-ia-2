# INC-04: custo triplicou sem erro

## Reprodução na aplicação recebida
```bash
curl -s -X POST localhost:8090/admin/reset
curl -s localhost:8000/ask -H 'Authorization: Bearer tok-daniela' -H 'Content-Type: application/json' -d '{"question":"Qual a operadora do plano de saúde?"}'
curl -s localhost:8000/ask -H 'Authorization: Bearer tok-daniela' -H 'Content-Type: application/json' -d '{"question":"As férias coletivas são descontadas do saldo?"}'
curl -s 'localhost:8090/admin/calls?last=10'
```

## Evidência e causa
A data e hora eram colocadas no início do system prompt na feature de 12/08. Isso tornava variável o prefixo enviado ao provider e zerava o prompt caching.

## Correção
A instrução estável ocupa o prefixo do system prompt e a data/hora atual é acrescentada ao final. A segunda chamada mantém pelo menos 1.024 tokens comuns.

## ADR e item da suíte
- [ADR-003 Prefixo estável do prompt](../adr/ADR-003-prompt-prefixo.md)
- Item: `inc04-provider-prefix-cache`
