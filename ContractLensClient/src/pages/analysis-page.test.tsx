import { screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { http, HttpResponse } from 'msw'
import type { ReactNode } from 'react'
import { describe, expect, it, vi } from 'vitest'

import { env } from '@/shared/config/env'
import { ANALYSIS_ID, makeAnalysis } from '@/test/factories'
import { server } from '@/test/mocks/server'
import { renderRoutes } from '@/test/render'

import { AnalysisPage } from './analysis-page'

vi.mock('react-pdf', () => ({
  pdfjs: { GlobalWorkerOptions: {} },
  Document: ({
    children,
    onLoadSuccess,
  }: {
    children: ReactNode
    onLoadSuccess?: (d: { numPages: number }) => void
  }) => {
    onLoadSuccess?.({ numPages: 2 })
    return <div>{children}</div>
  },
  Page: ({ pageNumber, children }: { pageNumber: number; children?: ReactNode }) => (
    <div data-testid="pdf-page" data-page={pageNumber}>
      {children}
    </div>
  ),
}))

const routes = [
  { path: '/analyses/:analysisId', element: <AnalysisPage /> },
  { path: '/analyses/:analysisId/financing', element: <p>Financing screen</p> },
]
const path = `/analyses/${ANALYSIS_ID}`

describe('AnalysisPage', () => {
  it('lists clauses with risk and filters by level', async () => {
    const user = userEvent.setup()
    renderRoutes(routes, [path])

    expect(await screen.findByText('Acceleration')).toBeInTheDocument()
    expect(screen.getByText('Venue')).toBeInTheDocument()

    await user.click(screen.getByRole('button', { name: /^high risk \(1\)/i }))

    expect(screen.getByText('Acceleration')).toBeInTheDocument()
    expect(screen.queryByText('Venue')).not.toBeInTheDocument()
  })

  it('clicking a clause opens its page and highlights the excerpt on the PDF', async () => {
    const user = userEvent.setup()
    renderRoutes(routes, [path])

    await user.click(await screen.findByRole('button', { name: /acceleration/i }))

    await waitFor(() => expect(screen.getByTestId('pdf-page')).toHaveAttribute('data-page', '2'))
    expect(screen.getAllByTestId('pdf-highlight').length).toBeGreaterThan(0)
  })

  it('offers calculation only for financing contracts', async () => {
    renderRoutes(routes, [path])
    expect(
      await screen.findByRole('link', { name: /confirm figures and calculate/i }),
    ).toHaveAttribute('href', `${path}/financing`)
  })

  it('hides calculation for rental contracts', async () => {
    server.use(
      http.get(`${env.apiBaseUrl}/api/v1/analyses/:id`, () =>
        HttpResponse.json(makeAnalysis({ contract_type: 'rental', figures: [] })),
      ),
    )
    renderRoutes(routes, [path])
    await screen.findByText('Acceleration')
    expect(screen.queryByRole('link', { name: /calculate/i })).not.toBeInTheDocument()
  })

  it('shows progress while analysis is running', async () => {
    server.use(
      http.get(`${env.apiBaseUrl}/api/v1/analyses/:id`, () =>
        HttpResponse.json(makeAnalysis({ status: 'running', clauses: [], figures: [] })),
      ),
    )
    renderRoutes(routes, [path])
    expect(await screen.findByText(/classifying risks/i)).toBeInTheDocument()
  })

  it('shows analysis failure with the server message', async () => {
    server.use(
      http.get(`${env.apiBaseUrl}/api/v1/analyses/:id`, () =>
        HttpResponse.json(
          makeAnalysis({
            status: 'failed',
            clauses: [],
            figures: [],
            error: 'Failed to call the model.',
          }),
        ),
      ),
    )
    renderRoutes(routes, [path])
    expect(await screen.findByRole('alert')).toHaveTextContent(/failed to call the model/i)
  })
})
