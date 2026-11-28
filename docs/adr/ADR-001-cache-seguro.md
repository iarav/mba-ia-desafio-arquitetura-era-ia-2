# ADR-001: chave e política do cache de respostas

Nível: solução

## Incidente
INC-01 e INC-02.

## Contexto
O cache compartilhava respostas entre tenants e colaboradores e fazia perguntas pessoais reaparecerem com dados antigos.

## Opções consideradas
- Desligar todo o cache.
- Separar apenas pelo tenant.
- Proibir respostas pessoais no cache e separar respostas políticas por tenant.

## Decisão
Manter cache exato e semântico. A chave exata usa tenant e pergunta normalizada. O semântico filtra por tenant e valida as fontes atuais. Perguntas pessoais consultam o HR e nunca são gravadas ou lidas do cache.

## Evidência
Itens `inc01-tenant-and-personal-cache` e `inc02-personal-vacation-current`.
