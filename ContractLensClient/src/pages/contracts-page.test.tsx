import { screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { http, HttpResponse } from 'msw'
import { beforeEach, describe, expect, it } from 'vitest'

import { env } from '@/shared/config/env'
import { ANALYSIS_ID, CONTRACT_ID, makeContract } from '@/test/factories'
import { server } from '@/test/mocks/server'
import { renderRoutes } from '@/test/render'
import { seedSession } from '@/test/session'

import { ContractsPage } from './contracts-page'

const routes = [
  { path: '/contracts', element: <ContractsPage /> },
  { path: '/analyses/:analysisId', element: <p>Analysis page</p> },
  { path: '/upload', element: <p>Upload page</p> },
]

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

function contractsEnvelope(
  items: ReturnType<typeof makeContract>[],
  total = items.length,
  page = 1,
  pageSize = 10,
) {
  return { items, total, page, page_size: pageSize }
}

describe('ContractsPage', () => {
  beforeEach(() => {
    seedSession()
  })

  it('debounces search into the URL and resets to page 1', async () => {
    const user = userEvent.setup()
    const { router } = renderRoutes(routes, ['/contracts?pagina=2'])

    expect(await screen.findByText('financing.pdf')).toBeInTheDocument()
    const search = screen.getByLabelText(/search contracts/i)
    await user.clear(search)
    await user.type(search, 'financing')

    await waitFor(
      () => {
        expect(router.state.location.search).toContain('busca=financing')
        expect(router.state.location.search).not.toContain('pagina=')
      },
      { timeout: 1500 },
    )
  })

  it('paginates through URL state', async () => {
    server.use(
      http.get(url('/api/v1/contracts'), ({ request }) => {
        const page = Number(new URL(request.url).searchParams.get('page') ?? '1')
        return HttpResponse.json(
          contractsEnvelope([makeContract({ filename: `page-${page}.pdf` })], 25, page, 10),
        )
      }),
    )
    const user = userEvent.setup()
    const { router } = renderRoutes(routes, ['/contracts'])

    expect(await screen.findByText('page-1.pdf')).toBeInTheDocument()
    await user.click(screen.getByRole('button', { name: /next page/i }))

    await waitFor(() => {
      expect(router.state.location.search).toContain('pagina=2')
    })
    expect(await screen.findByText('page-2.pdf')).toBeInTheDocument()
  })

  it('cancels delete without removing the contract', async () => {
    const user = userEvent.setup()
    renderRoutes(routes, ['/contracts'])

    expect(await screen.findByText('financing.pdf')).toBeInTheDocument()
    await user.click(screen.getByRole('button', { name: /delete contract/i }))
    const dialog = await screen.findByRole('dialog')
    expect(dialog).toHaveTextContent(/cannot be undone/i)
    await user.click(within(dialog).getByRole('button', { name: /cancel/i }))

    await waitFor(() => expect(screen.queryByRole('dialog')).not.toBeInTheDocument())
    expect(screen.getByText('financing.pdf')).toBeInTheDocument()
  })

  it('confirms delete and removes the contract from the list', async () => {
    let deleted = false
    server.use(
      http.delete(url('/api/v1/contracts/:id'), () => {
        deleted = true
        return new HttpResponse(null, { status: 204 })
      }),
      http.get(url('/api/v1/contracts'), () =>
        HttpResponse.json(contractsEnvelope(deleted ? [] : [makeContract()], deleted ? 0 : 1)),
      ),
      http.get(url('/api/v1/analyses'), () =>
        HttpResponse.json({
          items: deleted ? [] : [analysisSummary],
          total: deleted ? 0 : 1,
          page: 1,
          page_size: 50,
        }),
      ),
    )
    const user = userEvent.setup()
    renderRoutes(routes, ['/contracts'])

    expect(await screen.findByText('financing.pdf')).toBeInTheDocument()
    await user.click(screen.getByRole('button', { name: /delete contract/i }))
    await user.click(
      within(await screen.findByRole('dialog')).getByRole('button', { name: /^delete contract$/i }),
    )

    await waitFor(() => expect(screen.queryByText('financing.pdf')).not.toBeInTheDocument())
    expect(await screen.findByText(/have not uploaded any contracts/i)).toBeInTheDocument()
  })

  it('starts reanalysis and navigates on success', async () => {
    const user = userEvent.setup()
    renderRoutes(routes, ['/contracts'])

    expect(await screen.findByText('financing.pdf')).toBeInTheDocument()
    await user.click(screen.getByRole('button', { name: /reanalyze/i }))
    expect(await screen.findByText('Analysis page')).toBeInTheDocument()
  })

  it('shows the conflict message when reanalysis returns 409', async () => {
    server.use(
      http.post(url('/api/v1/contracts/:id/analyses'), () =>
        HttpResponse.json(
          {
            error: {
              code: 'analysis_already_running',
              message: 'Já existe uma análise em andamento para este contrato.',
            },
          },
          { status: 409 },
        ),
      ),
    )
    const user = userEvent.setup()
    renderRoutes(routes, ['/contracts'])

    expect(await screen.findByText('financing.pdf')).toBeInTheDocument()
    await user.click(screen.getByRole('button', { name: /reanalyze/i }))
    expect(await screen.findByText(/análise em andamento/i)).toBeInTheDocument()
  })

  it('shows the empty state when there are no contracts', async () => {
    server.use(
      http.get(url('/api/v1/contracts'), () => HttpResponse.json(contractsEnvelope([], 0))),
      http.get(url('/api/v1/analyses'), () =>
        HttpResponse.json({ items: [], total: 0, page: 1, page_size: 50 }),
      ),
    )
    renderRoutes(routes, ['/contracts'])
    expect(await screen.findByText(/have not uploaded any contracts/i)).toBeInTheDocument()
  })

  it('shows no-results state for an unmatched search', async () => {
    server.use(
      http.get(url('/api/v1/contracts'), () => HttpResponse.json(contractsEnvelope([], 0))),
      http.get(url('/api/v1/analyses'), () =>
        HttpResponse.json({ items: [], total: 0, page: 1, page_size: 50 }),
      ),
    )
    renderRoutes(routes, ['/contracts?busca=missing'])
    expect(await screen.findByText(/no contracts found for this search/i)).toBeInTheDocument()
    expect(screen.getByRole('button', { name: /clear search/i })).toBeInTheDocument()
  })

  it('shows an error alert when the contracts request fails', async () => {
    server.use(
      http.get(url('/api/v1/contracts'), () =>
        HttpResponse.json(
          { error: { code: 'server_error', message: 'Contracts unavailable.' } },
          { status: 500 },
        ),
      ),
    )
    renderRoutes(routes, ['/contracts'])
    expect(await screen.findByText(/could not load contracts/i)).toBeInTheDocument()
    expect(screen.getByText(/contracts unavailable/i)).toBeInTheDocument()
  })
})
