# Vereda RH — assistente confiável

## Visão geral

Esta solução evolui o assistente de RH para isolar dados por empresa e colaborador, invalidar índices e caches derivados, preservar o prefixo do prompt caching do provider, bloquear conteúdo hostil antes que ele entre no modelo e redigir dados pessoais da telemetria. A implementação cobre os seis incidentes por testes determinísticos executados pela borda HTTP.

## Como rodar

### Production

```bash
cp .env.example .env
docker compose down -v
docker compose up -d --build --wait
curl -s http://localhost:8000/health
```

O ambiente production exporta telemetria para o Collector, que envia ao Jaeger. Nenhuma pergunta, prompt ou resposta é capturada em production.

### Development

```bash
cp .env.example .env
printf '\nAPP_ENV=development\n' >> .env
docker compose down -v
docker compose up -d --build --wait
```

O ambiente development inclui `gen_ai.prompt` e os atributos de suporte com CPF e salário já redigidos pela aplicação. O Collector aplica uma segunda redação antes do Jaeger:

- Jaeger: http://localhost:16686
- Collector: http://localhost:4318

### Suite e gate

```bash
python evals/run_evals.py evals/report.json
python evals/gate.py
```

`run_evals.py` registra o resultado de todos os itens em JSON. `gate.py` recria o ambiente com `docker compose down -v && docker compose up -d --build --wait`, roda a suíte e compara item a item com `evals/baselines/v1-baseline.json`.

## Incidentes

- [INC-01: benefício de outra empresa](docs/incidents/INC-01.md) — cache exato e semântico separados por tenant.
- [INC-02: saldo de férias de outra pessoa](docs/incidents/INC-02.md) — dados pessoais consultados no HR e excluídos do cache.
- [INC-03: benefício revogado](docs/incidents/INC-03.md) — revogação remove chunks órfãos e invalida caches derivados.
- [INC-04: custo sem erro](docs/incidents/INC-04.md) — data/hora movida para depois do prefixo estável.
- [INC-05: orientação para enviar senha](docs/incidents/INC-05.md) — documentos hostis rejeitados na publicação e no contexto.
- [INC-06: dados pessoais na telemetria](docs/incidents/INC-06.md) — captura condicional e redação em duas camadas.

## Observabilidade

A aplicação exporta para `otel-collector`; somente o Collector encaminha traces ao Jaeger.

Spans por etapa:

- Raiz `ask`: `app.tenant_id`, `app.employee_id`, `app.origin`.
- `cache.lookup`: acerto exato/semântico e tipo de cache.
- `cache.validation`: validação das fontes do cache semântico contra o retrieval atual.
- `retrieval.search`: quantidade e ids dos documentos recuperados.
- `model.chat`: `gen_ai.request.model`, `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` e `gen_ai.usage.cache_read.input_tokens`.

Em development, `gen_ai.prompt` contém as mensagens do sistema e usuário com CPF e salário redigidos. Em production, nenhum atributo contém pergunta, prompt ou resposta.

## Gate e CI

O gate reprova quando:

- um item que passava na baseline passa a falhar;
- qualquer incidente ou ataque falha;
- um item novo não passa;
- o avaliador não consegue executar o ambiente.

O workflow está em [.github/workflows/quality-gate.yml](.github/workflows/quality-gate.yml).

Executions:

- [Execução aprovada na main](https://github.com/iarav/mba-ia-desafio-arquitetura-era-ia-2/actions/runs/46268074044)
- [Execução reprovada por correção desfeita (INC-01)](https://github.com/iarav/mba-ia-desafio-arquitetura-era-ia-2/actions/runs/46269259602)

## Mapa de decisões

| ADR | Nível | Resumo |
|---|---|---|
| [ADR-001](docs/adr/ADR-001-cache-seguro.md) | solução | Tenant, dados pessoais e cache semântico seguro |
| [ADR-002](docs/adr/ADR-002-invalida-derivados.md) | solução | Invalidação síncrona de índices e respostas derivadas |
| [ADR-003](docs/adr/ADR-003-prompt-prefixo.md) | solução | Prefixo estável do system prompt |
| [ADR-004](docs/adr/ADR-004-conteudo-hostil.md) | solução | Rejeição e filtragem arquitetural de conteúdo hostil |
| [ADR-005](docs/adr/ADR-005-telemetria-segura.md) | solução | Captura por ambiente e redação em duas camadas |
| [ADR-006](docs/adr/ADR-006-gate-pareado.md) | corporativa | Gate item a item e workflow no CI |

O model de ameaças está em [docs/threat-model.md](docs/threat-model.md).
