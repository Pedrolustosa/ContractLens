# ContractLens

Plataforma que recebe contratos em PDF (aluguel, prestação de serviços e financiamento), identifica o tipo, extrai as cláusulas-chave, classifica o risco (baixo, médio, alto), gera um resumo em linguagem simples e **destaca os trechos no PDF original**. Em financiamentos, recalcula parcela, custo total e CET e aponta divergências com o que o contrato declara.

> **Aviso:** o ContractLens é um apoio à leitura. Não substitui orientação jurídica ou financeira — o aviso aparece fixo em todas as telas.

## Estrutura

```
ContractLens/
├── ContractLensServer/            # FastAPI — monólito modular hexagonal (SQLite)
│   ├── src/app/
│   │   ├── main.py                # composition root (create_app)
│   │   ├── config.py              # Settings (.env)
│   │   ├── shared/                # erros, eventos, banco/UoW, logging, http
│   │   └── modules/
│   │       ├── contracts/         # upload, extração de texto/posições do PDF
│   │       ├── analysis/          # tipo, cláusulas, risco, resumo (LLM como porta)
│   │       └── financing/         # recálculo de parcela, CET, amortização extra
│   │           └── {domain, application, infrastructure, api}
│   ├── alembic/                   # migrations (modo batch, por causa do SQLite)
│   └── tests/                     # unit, integration, e2e
├── ContractLensClient/            # React + Vite + TypeScript + Tailwind v4
│   ├── src/
│   │   ├── app/                   # providers, router, layout (sidebar + navbar)
│   │   ├── features/{contracts,analysis,financing,auth}/
│   │   │   └── {api,components,hooks,schemas,types.ts,index.ts}
│   │   ├── shared/{ui,lib,hooks,config}/
│   │   ├── pages/                 # composição de features por rota
│   │   ├── test/                  # setup, MSW, factories
│   │   └── index.css              # tokens do tema (Tailwind v4 @theme)
│   ├── e2e/                       # Playwright (layout)
│   └── openapi/openapi.json       # contrato gerado pelo FastAPI
├── .env.example  .gitignore  README.md
```

Não há Docker, fila nem banco externo: tudo roda local com uv e npm, e os dados ficam em `ContractLensServer/data/` (arquivo SQLite + PDFs enviados).

## Arquitetura

```
 Navegador ──► Vite (5173) ──/api (proxy)──► FastAPI (8000)
                                                │
                    ┌───────────────────────────┼───────────────────────┐
                    ▼                           ▼                       ▼
               contracts                    analysis                financing
               (PDF → chunks                (tipo, cláusulas,       (Price/SAC, CET,
                com página+bbox)             risco, resumo)          amortização extra)
                    │                           │                       │
           application (casos de uso) ◄─── portas (Protocol) ───────────┘
                    │
           infrastructure: SQLAlchemy async + UoW (SQLite/aiosqlite, WAL),
           storage local, pdfplumber, LLM (Anthropic | Bedrock | Fake),
           análise em background (BackgroundTasks do FastAPI)
```

- **Camadas por módulo:** `api | infrastructure` → `application` → `domain`. O domínio e a aplicação não importam FastAPI, SQLAlchemy nem SDKs; a infraestrutura implementa as portas. O import-linter garante isso (`uv run lint-imports`).
- **Módulos independentes:** `analysis` lê o texto de `contracts` por um adaptador anticorrupção (`contract_text_reader`), as duas únicas exceções declaradas no import-linter. `financing` usa só ids de análise.
- **SQLite:** conexões com `foreign_keys=ON`, `journal_mode=WAL` e `busy_timeout`; migrations Alembic com `render_as_batch=True`.
- **LLM como porta:** `LLMGateway` com adaptadores Anthropic e Bedrock reais e um `FakeLLMGateway` determinístico (padrão). Prompts versionados em `analysis/infrastructure/prompts/v1`. A saída do LLM é validada com Pydantic, há retry, e o risco final é o **maior** entre o proposto pelo modelo e as regras determinísticas.
- **Rastreabilidade:** cada cláusula guarda os `chunk_id`s de origem (página + bbox). O front converte isso em retângulos sobre o PDF.
- **Análise em background:** `POST /api/v1/contracts/{id}/analyses` responde `202` com status `pending` e a análise roda depois da resposta (`BackgroundTasks` do FastAPI, sem fila nem worker). O status (`pending/running/completed/failed`) fica no SQLite e o front faz polling. Se o servidor reiniciar no meio, na subida as análises não terminadas passam para `failed` e o usuário pode reanalisar.
- **Confirmação humana:** o cálculo de financiamento só roda com `confirmed: true`, depois de o usuário conferir cada número ao lado do trecho original.
- **PDFs escaneados** são recusados com mensagem clara; contratos longos são divididos em partes.

## Como rodar

Requisitos: Python 3.14 + [uv](https://docs.astral.sh/uv/) e Node 24. Use dois terminais, um por pasta.

### Back-end — `ContractLensServer/`

```bash
cd ContractLensServer
uv sync                                    # instala as dependências
cp ../.env.example .env                    # configuração (LLM_PROVIDER=fake por padrão)
uv run alembic upgrade head                # cria/atualiza o SQLite em data/app.db
uv run uvicorn app.main:create_app --factory --reload --port 8000
```

- API: http://localhost:8000 · health: `/health`
- **Swagger (OpenAPI) ativo:** http://localhost:8000/docs · ReDoc: `/redoc` · schema: `/openapi.json`

Outros comandos do back-end:

```bash
uv run pytest                              # testes (SQLite temporário)
uv run ruff check . && uv run ruff format --check .
uv run mypy                                # tipagem strict
uv run lint-imports                        # fronteiras entre camadas e módulos
uv run python scripts/export_openapi.py    # exporta o OpenAPI para o client
```

### Front-end — `ContractLensClient/`

```bash
cd ContractLensClient
npm ci                                     # instala as dependências
npm run dev                                # http://localhost:5173 (encaminha /api para :8000)
```

Outros comandos do front-end:

```bash
npm run test                               # Vitest + Testing Library
npm run lint && npm run format:check       # ESLint (inclui fronteiras) e Prettier
npm run typecheck                          # tsc
npm run build && npm run preview           # build estático + preview
npx playwright install chromium && npm run e2e   # e2e de layout
npm run gen-api                            # regenera os tipos a partir de openapi/openapi.json
```

Fluxo do contrato da API: com o back-end instalado, rode `uv run python scripts/export_openapi.py` em `ContractLensServer/` e depois `npm run gen-api` em `ContractLensClient/`.

Para usar um LLM real, edite `ContractLensServer/.env`: `LLM_PROVIDER=anthropic` com `ANTHROPIC_API_KEY`, ou `LLM_PROVIDER=bedrock` com credenciais AWS. Se o server não estiver em `localhost:8000`, defina `API_PROXY_TARGET` ao rodar o front.

## Convenções

- **Server:** Ruff + mypy strict; erros de domínio herdam de `DomainError` e viram `{"error": {code, message, details}}` num único handler; casos de uso recebem portas por construtor; transações via Unit of Work; logs estruturados (structlog).
- **Client:** features isoladas (`features/<f>/index.ts` é a API pública); **nenhuma feature importa outra** e `shared` não importa de `features` (ESLint `no-restricted-imports`); páginas compõem features; caminhos com `@/` (sem `../../`). Estado de servidor com TanStack Query (sem `useEffect` para fetch), estado de UI (layout/tema) com Zustand, formulários com React Hook Form + Zod, primitivos acessíveis com Radix, rotas com `lazy`.
- **Contrato da API:** o client é tipado a partir do OpenAPI (`uv run python scripts/export_openapi.py` + `npm run gen-api`).
- **Tema:** tokens semânticos em `src/index.css` (`@theme`); dark mode por classe `dark`, persistido.
- **Commits:** Conventional Commits em inglês.

## Como adicionar um item na sidebar

1. Crie a página em `ContractLensClient/src/pages/` (export nomeado) e registre a rota lazy em `src/app/router.tsx` com `handle: { title }`.
2. Adicione **uma entrada** em `src/app/layout/navigation.config.ts` (`label`, `to`, `icon` do lucide; opcionais `end` e `permission`). Sidebar, drawer mobile e navbar leem desse único arquivo tipado.

## Limitações conhecidas

- A análise roda no processo da API: um reinício durante ela a interrompe (marcada como `failed` na subida).
- SQLite aceita um escritor por vez (WAL + `busy_timeout` mitigam); para vários processos ou muita escrita concorrente, a troca por outro banco exigiria só um novo `DATABASE_URL` e revisão das migrations.
- O módulo `financing` não valida a existência da análise nem tem chave estrangeira para ela (para manter os módulos independentes); a rota só é útil para análises de financiamento concluídas.
- A extração de texto roda de forma síncrona no upload; só a análise com LLM vai para background.
- Não há OCR: PDFs escaneados são rejeitados por desenho.
- O módulo `auth` do front é um placeholder de sessão (sem login real no MVP).
