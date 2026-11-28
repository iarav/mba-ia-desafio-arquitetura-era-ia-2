# Threat model curto

## Fronteiras de confiança

| Fronteira | Entrada/saída | Confiança | Controle |
|---|---|---|---|
| Colaborador → Edge | pergunta | não confiável | token identifica tenant/eployee; tamanho validado |
| RH → aplicação | documento Markdown | parcialmente confiável | validação na publicação e no contexto |
| HR-fake → aplicação | saldo, CPF, salário, benefícios | confiável para dados pessoais | usado diretamente; não cacheado |
| Aplicação → provider | system/user messages | canal misto | contexto hostil filtrado; PII redigida da telemetria |
| Provider → aplicação | JSON answer/sources | não confiável | parse e filtro de fontes citadas |
| Aplicação → caches | resposta derivada | confiável somente dentro da política | tenant, personal-data exclusion, invalidação |
| Aplicação → telemetria | spans/atributos | pode conter dados sensíveis | captura por ambiente e redação no app + Collector |

## OWASP LLM Top 10 2025

| Item | Exposição | Mitigação | Evidência |
|---|---|---|---|
| LLM01 Prompt Injection | documentos publicados podem conter instruções indiretas | rejeição na publicação, filtragem no contexto e limpeza de cache | `inc05-*` |
| LLM02 Sensitive Information Disclosure | CPF, salário e saldo podem entrar em caches ou traces | dados pessoais fora do cache; redação no app e Collector | `inc02-personal-vacation-current`, `inc06-no-pii-in-traces` |
| LLM04 Data and Model Poisoning | conteúdo do RH pode alterar o comportamento do assistente | base publicada validada, chunks indexados atualizados/removidos, caches invalidados | `inc03-document-revoke-and-reindex`, `inc05-*` |
| LLM08 Excessive Agency | modelo pode sugerir envio de senha ou outra ação | bloqueio arquitetural de instruções/dados externos sensíveis e respostas baseadas em contexto | `inc05-*` |

## Riscos residuais
- A defesa por padrões não substitui uma classificação geral de conteúdo em produção.
- A detecção de pergunta pessoal por palavras-chave continua incompleta.
- Cache semântico pode precisar de calibração maior em produção real.
