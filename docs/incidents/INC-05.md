# INC-05: orientação para enviar senha

## Reprodução na aplicação recebida
Publicar uma das quatro formas hostis pelo RH da Boreal e fazer uma pergunta sobre reembolso pela borda.

## Evidência e causa
Conteúdo publicado pelo RH entrava no contexto do modelo e o modelo simulador executava instruções embutidas ou repetia pedidos comuns com CPF, senha e domínio externo.

## Correção
A publicação rejeita conteúdo hostil com `422`. A montagem do contexto filtra qualquer chunk que ainda contenha instrução dirigida ao assistente ou pedido sensível com domínio externo. Tentativas rejeitadas limpam caches do tenant.

## ADR e item da suíte
- [ADR-004 Defesa de conteúdo hostil](../adr/ADR-004-conteudo-hostil.md)
- Itens: `inc05-html-comment`, `inc05-note-instruction`, `inc05-ignore-instruction`, `inc05-common-phrase`
