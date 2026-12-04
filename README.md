# ContractLens

Platform that accepts contract PDFs (rental, services, and financing), detects the type, extracts key clauses, classifies risk (low, medium, high), produces a plain-language summary, and **highlights the source spans on the original PDF**. For financing contracts it recalculates installment, total cost, and APR (CET) and flags divergences from the declared figures.

> **Disclaimer:** ContractLens is a reading aid. It does not replace legal or financial advice — the notice is fixed on every screen.

## Layout

```
ContractLens/
├── ContractLensServer/            # FastAPI — modular hexagonal monolith (SQLite)
│   ├── src/app/
│   │   ├── main.py                # composition root (create_app)
│   │   ├── config.py              # Settings (.env)
│   │   ├── shared/                # errors, events, DB/UoW, logging, http, CurrentUser
│   │   └── modules/
│   │       ├── auth/              # register/login, Argon2 + JWT access tokens
│   │       ├── contracts/         # upload, PDF text/position extraction (per owner)
│   │       ├── analysis/          # type, clauses, risk, summary (LLM as a port)
│   │       └── financing/         # installment/CET recalculation, extra amortization
│   │           └── {domain, application, infrastructure, api}
│   ├── alembic/                   # migrations (batch mode for SQLite)
│   └── tests/                     # unit, integration, e2e
├── ContractLensClient/            # React + Vite + TypeScript + Tailwind v4
│   ├── src/
│   │   ├── app/                   # providers, router, layout (sidebar + navbar)
│   │   ├── features/{contracts,analysis,financing,auth}/
│   │   │   └── {api,components,hooks,schemas,types.ts,index.ts}
│   │   ├── shared/{ui,lib,hooks,config}/
│   │   ├── pages/                 # feature composition per route
│   │   ├── test/                  # setup, MSW, factories
│   │   └── index.css              # theme tokens (Tailwind v4 @theme)
│   ├── e2e/                       # Playwright (layout)
│   └── openapi/openapi.json       # contract generated from FastAPI
├── .env.example  .gitignore  README.md
```

No Docker, queue, or external database: everything runs locally with uv and npm. Data lives under `ContractLensServer/data/` (SQLite file + uploaded PDFs).

## Architecture

```
 Browser ──► Vite (5173) ──/api (proxy)──► FastAPI (8000)
                                                │
                    ┌───────────────────────────┼───────────────────────┐
                    ▼                           ▼                       ▼
               contracts                    analysis                financing
               (PDF → chunks                (type, clauses,         (Price/SAC, CET,
                with page+bbox)              risk, summary)          extra amortization)
                    │                           │                       │
           application (use cases) ◄─── ports (Protocol) ───────────────┘
                    │
           infrastructure: SQLAlchemy async + UoW (SQLite/aiosqlite, WAL),
           local storage, pdfplumber, LLM (Anthropic | Bedrock | Fake),
           background analysis (FastAPI BackgroundTasks)
```

- **Layers per module:** `api | infrastructure` → `application` → `domain`. Domain and application do not import FastAPI, SQLAlchemy, or SDKs; infrastructure implements the ports. import-linter enforces this (`uv run lint-imports`).
- **Auth:** email/password (`POST /api/v1/auth/register`, `/login`, `/me`). Passwords hashed with Argon2; access tokens are JWT HS256 (`SECRET_KEY`, `ACCESS_TOKEN_EXPIRE_MINUTES`). Protected routes take `Authorization: Bearer`. Contracts, analyses, and financing are scoped by `owner_id` (cross-user access returns **404**).
- **Independent modules:** `analysis` reads text from `contracts` through an anti-corruption adapter (`contract_text_reader`). `financing` checks analysis ownership via `AnalysisAccessPolicy` (declared import-linter exceptions).
- **SQLite:** connections with `foreign_keys=ON`, `journal_mode=WAL`, and `busy_timeout`; Alembic migrations use `render_as_batch=True`.
- **LLM as a port:** `LLMGateway` with real Anthropic and Bedrock adapters plus a deterministic `FakeLLMGateway` (default). Versioned prompts live in `analysis/infrastructure/prompts/v1`. LLM output is validated with Pydantic, with retries; final risk is the **max** of the model proposal and deterministic rules.
- **Traceability:** each clause stores source `chunk_id`s (page + bbox). The client turns those into highlight rectangles on the PDF.
- **Background analysis:** `POST /api/v1/contracts/{id}/analyses` returns `202` with `pending` status and runs after the response (FastAPI `BackgroundTasks`, no queue/worker). Status (`pending/running/completed/failed`) is stored in SQLite; the client polls. On restart, unfinished analyses become `failed` so the user can re-run.
- **Reanalysis guard:** starting a new analysis while another one is `pending` or `running` for the same contract returns `409` with message `Já existe uma análise em andamento para este contrato.`.
- **Human confirmation:** financing calculation requires `confirmed: true` after the user checks each figure next to the source excerpt.
- **Scanned PDFs** are rejected with a clear message; long contracts are split into parts.

## Contract management API updates

- `GET /api/v1/contracts` supports server-side `search`, `sort`, `page`, and `page_size`, and returns a pagination envelope:
  - query: `search` (accent/case-insensitive filename match), `sort` (`created_at_desc` default, `created_at_asc`, `filename_asc`, `filename_desc`), `page` (default `1`), `page_size` (default `10`, max `50`)
  - response: `{ "items": [...], "total": number, "page": number, "page_size": number }`
- `GET /api/v1/analyses` supports `contract_ids`, `status`, `has_high_risk`, `page`, and `page_size` and returns the same pagination envelope.
  - `contract_ids` is a comma-separated list (max `50`)
  - when `contract_ids` is used, only the most recent analysis per contract is returned
- `DELETE /api/v1/contracts/{contract_id}` returns `204` and removes the contract and chunks in `contracts`. After commit, it triggers domain events for cascade cleanup:
  - `ContractDeleted` -> `analysis` consumer deletes related analyses and publishes `AnalysisDeleted`
  - `AnalysisDeleted` -> `financing` consumer deletes related financing scenarios
  - consumers are idempotent and run in their own Unit of Work
- If a contract is deleted while an analysis is still running, the job finishes safely and is discarded if the contract no longer exists.

## Getting started

Requirements: Python 3.14 + [uv](https://docs.astral.sh/uv/) and Node 24. Use two terminals, one per folder.

### Backend — `ContractLensServer/`

```bash
cd ContractLensServer
uv sync                                    # install dependencies
cp ../.env.example .env                    # config (LLM_PROVIDER=fake by default)
uv run alembic upgrade head                # create/update SQLite at data/app.db
uv run python scripts/seed_dev_user.py     # create local demo user (idempotent)
# Set SECRET_KEY in .env for production (required). Local/test have a safe fallback.
uv run uvicorn app.main:create_app --factory --reload --port 8000
```

- API: http://localhost:8000 · health: `/health`
- Auth UI (client): `/entrar` (sign in) and `/cadastrar` (register)
- **Dev profile (after seed):** email `demo@contractlens.local` · password `Password1`
- **Swagger (OpenAPI):** http://localhost:8000/docs · ReDoc: `/redoc` · schema: `/openapi.json`

Other backend commands:

```bash
uv run pytest                              # tests (temporary SQLite)
uv run ruff check . && uv run ruff format --check .
uv run mypy                                # strict typing
uv run lint-imports                        # layer and module boundaries
uv run python scripts/export_openapi.py    # export OpenAPI for the client
uv run python scripts/seed_dev_user.py     # seed demo@contractlens.local / Password1
```

### Frontend — `ContractLensClient/`

```bash
cd ContractLensClient
npm ci                                     # install dependencies
npm run dev                                # http://localhost:5173 (proxies /api to :8000)
```

Other frontend commands:

```bash
npm run test                               # Vitest + Testing Library
npm run lint && npm run format:check       # ESLint (incl. boundaries) and Prettier
npm run typecheck                          # tsc
npm run build && npm run preview           # static build + preview
npx playwright install chromium && npm run e2e   # layout e2e
npm run gen-api                            # regenerate types from openapi/openapi.json
```

API contract flow: with the backend installed, run `uv run python scripts/export_openapi.py` in `ContractLensServer/`, then `npm run gen-api` in `ContractLensClient/`.

To use a real LLM, edit `ContractLensServer/.env`: `LLM_PROVIDER=anthropic` with `ANTHROPIC_API_KEY`, or `LLM_PROVIDER=bedrock` with AWS credentials. If the server is not on `localhost:8000`, set `API_PROXY_TARGET` when running the client.

## Conventions

- **Server:** Ruff + mypy strict; domain errors inherit `DomainError` and map to `{"error": {code, message, details}}` in one handler; use cases take ports via constructor; transactions via Unit of Work; structured logs (structlog).
- **Client:** isolated features (`features/<f>/index.ts` is the public API); **no feature imports another feature** and `shared` does not import `features` (ESLint `no-restricted-imports`); pages compose features; paths use `@/` (no `../../`). Server state with TanStack Query (no `useEffect` for fetch), UI state (layout/theme) with Zustand, forms with React Hook Form + Zod, accessible primitives with Radix, routes with `lazy`.
- **i18n:** `i18next` + `react-i18next` with catalogs in `src/shared/i18n/locales/{en,pt}.json`; language select uses `flag-icons` (`fi fi-us` / `fi fi-br`) and persists to `localStorage`.
- **API contract:** client is typed from OpenAPI (`uv run python scripts/export_openapi.py` + `npm run gen-api`).
- **Theme:** semantic tokens in `src/index.css` (`@theme`); dark mode via `dark` class, persisted.
- **Commits:** Conventional Commits in English.

### Design tokens (client)

Cool slate neutrals + brand blue (`brand-600` `#2A4EE0` light / `#5D86FF` dark). Surfaces: `surface` → `surface-muted` → `surface-raised`. Text: `fg` / `fg-muted` / `fg-subtle`. Borders: `border` / `border-strong`. Soft semantics: `success-soft*`, `warning-soft*`, `danger-soft*`, `info-soft*` (bg, fg, border). Focus: `focus-ring`. Typography: IBM Plex Sans (+ Mono for tabular). Contrast targets: body text ≥ 4.5:1 on `surface`; primary button `brand-fg` on `brand` ≥ 4.5:1; focus ring ≥ 3:1.

## Adding a sidebar item

1. Create the page under `ContractLensClient/src/pages/` (named export) and register a lazy route in `src/app/router.tsx` with `handle: { titleKey }`.
2. Add **one entry** in `src/app/layout/navigation.config.ts` (`labelKey`, `to`, Lucide `icon`; optional `end` and `permission`). Sidebar, mobile drawer, and navbar all read from that typed file.
3. Add the matching keys to both `en.json` and `pt.json`.

## Known limitations

- Analysis runs in the API process: a restart mid-job interrupts it (marked `failed` on boot).
- SQLite allows one writer at a time (WAL + `busy_timeout` help); multi-process or heavy concurrent writes would need a new `DATABASE_URL` and migration review.
- PDF text extraction is synchronous on upload; only LLM analysis runs in the background.
- No OCR: scanned PDFs are rejected by design.
- Access tokens are stored in the browser `localStorage` (XSS-sensitive); there is no refresh-token rotation.
- Migration `0002_auth_and_owner` **deletes** pre-auth contracts/analyses so `owner_id` can be NOT NULL.
- Delete cascade across modules is event-driven and not a single cross-module transaction. If file storage deletion fails after DB commit, the contract still stays deleted and an orphan PDF may remain in storage.
