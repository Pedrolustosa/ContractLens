import { http, HttpResponse } from 'msw'

import { env } from '@/shared/config/env'

import { ANALYSIS_ID, CONTRACT_ID, makeAnalysis, makeContract, makeFinancing } from '../factories'

const url = (path: string) => `${env.apiBaseUrl}${path}`

export const handlers = [
  http.get(url('/api/v1/contracts'), () => HttpResponse.json([makeContract()])),
  http.get(url('/api/v1/contracts/:id'), () => HttpResponse.json(makeContract())),
  http.get(url('/api/v1/contracts/:id/file'), () =>
    HttpResponse.arrayBuffer(new TextEncoder().encode('%PDF-1.4 mock').buffer, {
      headers: { 'Content-Type': 'application/pdf' },
    }),
  ),
  http.post(url('/api/v1/contracts'), () => HttpResponse.json(makeContract(), { status: 201 })),
  http.get(url('/api/v1/analyses'), () =>
    HttpResponse.json([
      {
        id: ANALYSIS_ID,
        contract_id: CONTRACT_ID,
        status: 'completed',
        contract_type: 'financing',
        clause_count: 3,
        high_risk_count: 1,
        created_at: '2026-12-01T12:05:00Z',
      },
    ]),
  ),
  http.post(url('/api/v1/contracts/:id/analyses'), () =>
    HttpResponse.json(makeAnalysis({ status: 'pending', clauses: [], figures: [] }), {
      status: 202,
    }),
  ),
  http.get(url('/api/v1/analyses/:id'), () => HttpResponse.json(makeAnalysis())),
  http.get(url('/api/v1/analyses/:id/financing'), () =>
    HttpResponse.json(
      { error: { code: 'financing_not_found', message: 'No calculation yet.', details: {} } },
      { status: 404 },
    ),
  ),
  http.post(url('/api/v1/analyses/:id/financing'), () => HttpResponse.json(makeFinancing())),
]
