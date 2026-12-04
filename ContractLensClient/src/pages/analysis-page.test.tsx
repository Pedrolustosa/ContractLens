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

// pdf.js não roda no jsdom: o visualizador real é exercitado no e2e.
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
  { path: '/analises/:analysisId', element: <AnalysisPage /> },
  { path: '/analises/:analysisId/financiamento', element: <p>Tela de financiamento</p> },
]
const path = `/analises/${ANALYSIS_ID}`

describe('AnalysisPage', () => {
  it('lista as cláusulas com risco e filtra por nível', async () => {
    const user = userEvent.setup()
    renderRoutes(routes, [path])

    expect(await screen.findByText('Vencimento antecipado')).toBeInTheDocument()
    expect(screen.getByText('Foro')).toBeInTheDocument()

    await user.click(screen.getByRole('button', { name: /^risco alto \(1\)/i }))

    expect(screen.getByText('Vencimento antecipado')).toBeInTheDocument()
    expect(screen.queryByText('Foro')).not.toBeInTheDocument()
  })

  it('ao clicar numa cláusula, abre a página dela e destaca o trecho no PDF', async () => {
    const user = userEvent.setup()
    renderRoutes(routes, [path])

    await user.click(await screen.findByRole('button', { name: /vencimento antecipado/i }))

    await waitFor(() => expect(screen.getByTestId('pdf-page')).toHaveAttribute('data-page', '2'))
    expect(screen.getAllByTestId('pdf-highlight').length).toBeGreaterThan(0)
  })

  it('oferece o cálculo apenas para contratos de financiamento', async () => {
    renderRoutes(routes, [path])
    expect(
      await screen.findByRole('link', { name: /confirmar números e calcular/i }),
    ).toHaveAttribute('href', `${path}/financiamento`)
  })

  it('não oferece o cálculo em contratos de aluguel', async () => {
    server.use(
      http.get(`${env.apiBaseUrl}/api/v1/analyses/:id`, () =>
        HttpResponse.json(makeAnalysis({ contract_type: 'rental', figures: [] })),
      ),
    )
    renderRoutes(routes, [path])
    await screen.findByText('Vencimento antecipado')
    expect(screen.queryByRole('link', { name: /calcular/i })).not.toBeInTheDocument()
  })

  it('mostra o andamento enquanto a análise roda', async () => {
    server.use(
      http.get(`${env.apiBaseUrl}/api/v1/analyses/:id`, () =>
        HttpResponse.json(makeAnalysis({ status: 'running', clauses: [], figures: [] })),
      ),
    )
    renderRoutes(routes, [path])
    expect(await screen.findByText(/classificando os riscos/i)).toBeInTheDocument()
  })

  it('mostra a falha da análise com a mensagem do servidor', async () => {
    server.use(
      http.get(`${env.apiBaseUrl}/api/v1/analyses/:id`, () =>
        HttpResponse.json(
          makeAnalysis({
            status: 'failed',
            clauses: [],
            figures: [],
            error: 'Falha ao consultar o modelo.',
          }),
        ),
      ),
    )
    renderRoutes(routes, [path])
    expect(await screen.findByRole('alert')).toHaveTextContent(/falha ao consultar o modelo/i)
  })
})
