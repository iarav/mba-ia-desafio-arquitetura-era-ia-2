# ADR-002: invalidação de documentos derivados

Nível: solução

## Incidente
INC-03.

## Contexto
Documentos, chunks, índices e caches são estados derivados uns dos outros. Revogação e alteração precisam atualizar todos.

## Opções consideradas
- Deixar reindexação periódica.
- Remover manualmente chunks e caches.
- Invalidar sincronamente na publicação, revogação e reindexação.

## Decisão
Publicar limpa caches do tenant; revogar remove documento e chunks e limpa caches; reindexação remove chunks órfãos e substitui chunks alterados. O índice é reconstruído a partir do documento atual.

## Evidência
Item `inc03-document-revoke-and-reindex`.
