# ContractLens

<p align="center">
  <strong>AI-assisted contract PDF analysis</strong><br/>
  Detects contract type, extracts key clauses, classifies risk, summarizes in plain language, and highlights evidence on the original document.
</p>

<br/>

<p align="center"><b>Backend</b></p>
<p align="center">
  <img src="https://img.shields.io/badge/Python-FFD43B?style=for-the-badge&logo=python&logoColor=blue" alt="Python" />
  &nbsp;&nbsp;
  <img src="https://img.shields.io/badge/FastAPI-005571?style=for-the-badge&logo=fastapi&logoColor=white" alt="FastAPI" />
  &nbsp;&nbsp;
  <img src="https://img.shields.io/badge/SQLite-07405E?style=for-the-badge&logo=sqlite&logoColor=white" alt="SQLite" />
  &nbsp;&nbsp;
  <img src="https://img.shields.io/badge/Pydantic-E92063?style=for-the-badge&logo=Pydantic&logoColor=white" alt="Pydantic" />
  &nbsp;&nbsp;
  <img src="https://img.shields.io/badge/JWT-000000?style=for-the-badge&logo=JSON%20web%20tokens&logoColor=white" alt="JWT" />
</p>

<br/>

<p align="center"><b>Frontend</b></p>
<p align="center">
  <img src="https://img.shields.io/badge/TypeScript-007ACC?style=for-the-badge&logo=typescript&logoColor=white" alt="TypeScript" />
  &nbsp;&nbsp;
  <img src="https://img.shields.io/badge/React-20232A?style=for-the-badge&logo=react&logoColor=61DAFB" alt="React" />
  &nbsp;&nbsp;
  <img src="https://img.shields.io/badge/Vite-B73BFE?style=for-the-badge&logo=vite&logoColor=FFD62E" alt="Vite" />
  &nbsp;&nbsp;
  <img src="https://img.shields.io/badge/Tailwind_CSS-38B2AC?style=for-the-badge&logo=tailwind-css&logoColor=white" alt="Tailwind CSS" />
</p>
<p align="center">
  <img src="https://img.shields.io/badge/React_Query-FF4154?style=for-the-badge&logo=ReactQuery&logoColor=white" alt="React Query" />
  &nbsp;&nbsp;
  <img src="https://img.shields.io/badge/Zod-000000?style=for-the-badge&logo=zod&logoColor=3068B7" alt="Zod" />
  &nbsp;&nbsp;
  <img src="https://img.shields.io/badge/Node%20js-339933?style=for-the-badge&logo=nodedotjs&logoColor=white" alt="Node.js" />
</p>

<br/>

<p align="center"><b>LLM</b></p>
<p align="center">
  <img src="https://img.shields.io/badge/Claude-D97757?style=for-the-badge&logo=claude&logoColor=white" alt="Claude" />
  &nbsp;&nbsp;
  <img src="https://img.shields.io/badge/Amazon_Web_Services-FF9900?style=for-the-badge&logo=amazonwebservices&logoColor=white" alt="Amazon Web Services" />
</p>

<br/>

<p align="center"><b>Quality</b></p>
<p align="center">
  <img src="https://img.shields.io/badge/PyTest-0A9EDC?style=for-the-badge&logo=pytest&logoColor=white" alt="PyTest" />
  &nbsp;&nbsp;
  <img src="https://img.shields.io/badge/Vitest-%236E9F18?style=for-the-badge&logo=Vitest&logoColor=%23fcd703" alt="Vitest" />
  &nbsp;&nbsp;
  <img src="https://img.shields.io/badge/Playwright-45ba4b?style=for-the-badge&logo=Playwright&logoColor=white" alt="Playwright" />
  &nbsp;&nbsp;
  <img src="https://img.shields.io/badge/eslint-3A33D1?style=for-the-badge&logo=eslint&logoColor=white" alt="ESLint" />
  &nbsp;&nbsp;
  <img src="https://img.shields.io/badge/prettier-1A2C34?style=for-the-badge&logo=prettier&logoColor=F7BA3E" alt="Prettier" />
</p>

> **Disclaimer:** ContractLens is a reading aid. It does **not** replace legal or financial advice. The notice is fixed on every screen.

---

## Table of contents

- [Overview](#overview)
- [Features](#features)
- [Tech stack](#tech-stack)
- [Architecture](#architecture)
- [Repository layout](#repository-layout)
- [Getting started](#getting-started)
- [Contract management API](#contract-management-api)
- [Conventions](#conventions)
- [Known limitations](#known-limitations)

## Overview

ContractLens accepts rental, services, and financing contract PDFs. It detects the type, extracts key clauses, classifies risk (`low` / `medium` / `high`), produces a plain-language summary, and **highlights source spans on the original PDF**.

For financing contracts, it recalculates installment, total cost, and APR (CET), then flags divergences from the declared figures.

Everything runs locally: FastAPI + SQLite on the backend and React + Vite on the frontend. No Docker, queue, or external database.

## Features

- PDF upload with text and position extraction (page + bounding box)
- Email/password authentication (Argon2 + JWT Bearer)
- Background analysis with `pending` / `running` / `completed` / `failed` status
- Visual evidence highlighting in the PDF viewer
- Financing recalculation (Price/SAC, CET, extra amortization) with human confirmation
- Contract management: search, sort, pagination, reanalysis, and cascade delete
- On-demand analysis PDF report (`reports` module): summary, risk-ordered clauses, optional financing comparison — not stored on disk or in the database
- Owner-scoped data (`owner_id`); cross-user access returns **404**
- i18n (pt-BR / en) and light/dark theme

## Tech stack

### Backend — `ContractLensServer/`

| Layer | Technologies |
| --- | --- |
| API | FastAPI, Pydantic, JWT |
| Domain | Modular hexagonal monolith (`auth`, `contracts`, `analysis`, `financing`, `reports`) |
| Persistence | SQLAlchemy async + SQLite (WAL) + Alembic |
| Extraction | pdfplumber |
| Reports | reportlab (Platypus), generated on demand |
| LLM | `LLMGateway` port (Fake by default, Anthropic or Bedrock) |
| Quality | Ruff, mypy, import-linter, pytest |

### Frontend — `ContractLensClient/`

| Layer | Technologies |
| --- | --- |
| UI | React 19, TypeScript, Vite, Tailwind CSS v4 |
| State | TanStack Query, Zustand |
| Forms / validation | React Hook Form, Zod |
| PDF | react-pdf |
| Quality | ESLint, Prettier, Vitest, Playwright |

## Architecture

### Request flow

```mermaid
graph TB
  browser((Browser)) --> vite[Vite :5173]
  vite -->|/api proxy| fastapi[FastAPI :8000]

  fastapi --> auth[auth]
  fastapi --> contracts[contracts]
  fastapi --> analysis[analysis]
  fastapi --> financing[financing]
  fastapi --> reports[reports]

  auth --> sqlite[(SQLite + UoW)]
  contracts --> sqlite
  contracts --> storage[PDF storage]
  contracts --> pdfplumber[pdfplumber]
  analysis --> sqlite
  analysis --> llm[LLMGateway]
  analysis --> jobs[BackgroundTasks]
  financing --> sqlite
  reports --> reportlab[reportlab PDF]

  llm --> claude[Claude]
  llm --> bedrock[AWS Bedrock]
  llm --> fake[Fake LLM]
```

### Hexagonal layers per module

```mermaid
graph TB
  api[api] --> application[application]
  infrastructure[infrastructure] --> application
  application --> domain[domain]

  domain -.-> clean[No FastAPI / SQLAlchemy / SDKs]
```

### Cross-module collaboration

```mermaid
graph LR
  contracts[contracts] -->|ContractDeleted| analysis[analysis]
  analysis -->|AnalysisDeleted| financing[financing]
  analysis -->|contract_text_reader| contracts
  financing -->|AnalysisAccessPolicy| analysis
  reports[reports] -->|ACL GetAnalysis GetContract| analysis
  reports -->|ACL GetFinancing| financing
```

| Concern | How it works |
| --- | --- |
| **Layer rules** | `api \| infrastructure` → `application` → `domain`. Domain and application never import FastAPI, SQLAlchemy, or SDKs. Enforced by import-linter (`uv run lint-imports`). |
| **Auth** | `POST /api/v1/auth/register`, `/login`, `/me`. Argon2 passwords + JWT HS256 (`SECRET_KEY`, `ACCESS_TOKEN_EXPIRE_MINUTES`). |
| **Module isolation** | `analysis` reads text via `contract_text_reader`. `financing` checks ownership via `AnalysisAccessPolicy`. `reports` reads analysis/financing/contracts only through anticorruption adapters. |
| **LLM port** | `LLMGateway` with Fake / Anthropic / Bedrock. Output validated with Pydantic + retries. Final risk = **max**(model, rules). |
| **Background jobs** | `POST /api/v1/contracts/{id}/analyses` returns `202` and runs after the response. Unfinished jobs become `failed` on restart. |
| **Reanalysis** | Another `pending`/`running` analysis for the same contract → **409**. |
| **Cascade delete** | `DELETE /api/v1/contracts/{id}` publishes `ContractDeleted` → analysis cleanup → `AnalysisDeleted` → financing cleanup. |

## Repository layout

```mermaid
graph TB
  root[ContractLens]

  root --> server[ContractLensServer]
  root --> client[ContractLensClient]
  root --> env[.env.example]
  root --> readme[README.md]

  server --> sapp[src/app]
  server --> alembic[alembic]
  server --> stests[tests]
  server --> data[data]

  sapp --> main[main.py]
  sapp --> shareds[shared]
  sapp --> modules[modules]
  modules --> layers[domain / application / infrastructure / api]

  client --> csrc[src]
  client --> e2e[e2e]
  client --> openapi[openapi]

  csrc --> app[app]
  csrc --> features[features]
  csrc --> sharedc[shared]
  csrc --> pages[pages]
```

Local runtime data lives under `ContractLensServer/data/` (SQLite file + uploaded PDFs).

## Getting started

**Requirements:** Python 3.14 + [uv](https://docs.astral.sh/uv/) and Node 24. Use two terminals.

### Backend

```bash
cd ContractLensServer
uv sync
cp ../.env.example .env
uv run alembic upgrade head
uv run python scripts/seed_dev_user.py
uv run uvicorn app.main:create_app --factory --reload --port 8000
```

| Resource | URL / value |
| --- | --- |
| API | http://localhost:8000 |
| Health | `/health` |
| Swagger | http://localhost:8000/docs |
| ReDoc | `/redoc` |
| Demo user | `demo@contractlens.local` / `Password1` |

Useful commands:

```bash
uv run pytest
uv run ruff check . && uv run ruff format --check .
uv run mypy
uv run lint-imports
uv run python scripts/export_openapi.py
```

### Frontend

```bash
cd ContractLensClient
npm ci
npm run dev
```

App: http://localhost:5173 (proxies `/api` → `:8000`)  
Auth UI: `/entrar` (sign in) and `/cadastrar` (register)

Useful commands:

```bash
npm run test
npm run lint && npm run format:check
npm run typecheck
npm run build && npm run preview
npx playwright install chromium && npm run e2e
npm run gen-api
```

Typed API contract flow:

```bash
# ContractLensServer/
uv run python scripts/export_openapi.py

# ContractLensClient/
npm run gen-api
```

To use a real LLM, edit `ContractLensServer/.env`:

- `LLM_PROVIDER=anthropic` with `ANTHROPIC_API_KEY`
- or `LLM_PROVIDER=bedrock` with AWS credentials

If the API is not on `localhost:8000`, set `API_PROXY_TARGET` when running the client.

## Contract management API

| Endpoint | Behavior |
| --- | --- |
| `GET /api/v1/contracts` | Search (`search`), sort (`sort`), pagination (`page`, `page_size`). Response: `{ items, total, page, page_size }` |
| `GET /api/v1/analyses` | Filters `contract_ids`, `status`, `has_high_risk` + pagination with the same envelope. With `contract_ids`, returns only the latest analysis per contract |
| `POST /api/v1/contracts/{id}/analyses` | Starts analysis (`202`). Conflict with an in-progress analysis → `409` |
| `GET /api/v1/analyses/{id}/report` | On-demand PDF report (`application/pdf`, `Content-Disposition: attachment`). Incomplete analysis → `409`. Not persisted |
| `DELETE /api/v1/contracts/{id}` | Removes contract/chunks (`204`) and triggers cascade via events |

Main contract list parameters:

- `search` — filename match, case- and accent-insensitive
- `sort` — `created_at_desc` (default), `created_at_asc`, `filename_asc`, `filename_desc`
- `page` — default `1`
- `page_size` — default `10`, max `50`

## Conventions

- **Server:** Ruff + mypy strict; domain errors inherit `DomainError` and map to `{"error": {code, message, details}}`; use cases take ports via constructor; Unit of Work; structured logs (structlog).
- **Client:** isolated features (`features/<f>/index.ts` is the public API); features do not import each other; `shared` does not import `features`; pages compose features; paths use `@/`.
- **State:** TanStack Query for server state (no fetch `useEffect`); Zustand for UI state; forms with React Hook Form + Zod; accessible primitives with Radix.
- **i18n:** `i18next` with catalogs in `src/shared/i18n/locales/{en,pt}.json`.
- **Theme:** semantic tokens in `src/index.css` (`@theme`); dark mode via the `dark` class.
- **Commits:** Conventional Commits in English.

### Design tokens (client)

Cool slate neutrals + brand blue (`brand-600` `#2A4EE0` light / `#5D86FF` dark). Surfaces: `surface` → `surface-muted` → `surface-raised`. Text: `fg` / `fg-muted` / `fg-subtle`. Borders: `border` / `border-strong`. Soft semantics: `success-soft*`, `warning-soft*`, `danger-soft*`, `info-soft*`. Typography: IBM Plex Sans (+ Mono for tabular). Contrast targets: body text ≥ 4.5:1 on `surface`; primary button ≥ 4.5:1; focus ring ≥ 3:1.

### Adding a sidebar item

1. Create the page under `ContractLensClient/src/pages/` and register a lazy route in `src/app/router.tsx` with `handle: { titleKey }`.
2. Add **one entry** in `src/app/layout/navigation.config.ts` (`labelKey`, `to`, Lucide `icon`).
3. Add the matching keys to both `en.json` and `pt.json`.

## Known limitations

- Analysis runs in the API process: a restart mid-job interrupts it (marked `failed` on boot).
- SQLite allows one writer at a time (WAL + `busy_timeout` help); multi-process or heavy concurrent writes would need a new `DATABASE_URL`.
- PDF text extraction is synchronous on upload; only LLM analysis runs in the background.
- No OCR: scanned PDFs are rejected by design.
- Access tokens are stored in browser `localStorage` (XSS-sensitive); there is no refresh-token rotation.
- Migration `0002_auth_and_owner` **deletes** pre-auth contracts/analyses so `owner_id` can be NOT NULL.
- Delete cascade across modules is event-driven and not a single cross-module transaction. If file storage deletion fails after DB commit, the contract still stays deleted and an orphan PDF may remain in storage.
