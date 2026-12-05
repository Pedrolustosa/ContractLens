import { http, HttpResponse } from 'msw'

import { env } from '@/shared/config/env'

import { ANALYSIS_ID, CONTRACT_ID, makeAnalysis, makeContract, makeFinancing } from '../factories'

const url = (path: string) => `${env.apiBaseUrl}${path}`

const analysisSummary = {
  id: ANALYSIS_ID,
  contract_id: CONTRACT_ID,
  status: 'completed' as const,
  contract_type: 'financing' as const,
  clause_count: 3,
  high_risk_count: 1,
  created_at: '2026-12-01T12:05:00Z',
}

function pageEnvelope<T>(items: T[], request: Request, fallbackPageSize = 10) {
  const params = new URL(request.url).searchParams
  const page = Number(params.get('page') ?? '1')
  const pageSize = Number(params.get('page_size') ?? String(fallbackPageSize))
  return {
    items,
    total: items.length,
    page: Number.isFinite(page) && page > 0 ? page : 1,
    page_size: Number.isFinite(pageSize) && pageSize > 0 ? pageSize : fallbackPageSize,
  }
}

export const handlers = [
  http.get(url('/api/v1/contracts'), ({ request }) => {
    const search = (new URL(request.url).searchParams.get('search') ?? '').trim().toLowerCase()
    const contract = makeContract()
    const items =
      !search || contract.filename.toLowerCase().includes(search) ? [contract] : []
    return HttpResponse.json(pageEnvelope(items, request))
  }),
  http.get(url('/api/v1/contracts/:id'), () => HttpResponse.json(makeContract())),
  http.get(url('/api/v1/contracts/:id/file'), () =>
    HttpResponse.arrayBuffer(new TextEncoder().encode('%PDF-1.4 mock').buffer, {
      headers: { 'Content-Type': 'application/pdf' },
    }),
  ),
  http.post(url('/api/v1/contracts'), () => HttpResponse.json(makeContract(), { status: 201 })),
  http.delete(url('/api/v1/contracts/:id'), () => new HttpResponse(null, { status: 204 })),
  http.get(url('/api/v1/analyses'), ({ request }) =>
    HttpResponse.json(pageEnvelope([analysisSummary], request, 50)),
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
