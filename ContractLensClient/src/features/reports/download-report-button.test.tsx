import { screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { http, HttpResponse } from 'msw'
import type { ReactNode } from 'react'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { AnalysisPage } from '@/pages/analysis-page'
import { env } from '@/shared/config/env'
import { ANALYSIS_ID, makeAnalysis } from '@/test/factories'
import { server } from '@/test/mocks/server'
import { renderRoutes } from '@/test/render'
import { seedSession } from '@/test/session'

vi.mock('react-pdf', () => ({
  pdfjs: { GlobalWorkerOptions: {} },
  Document: ({
    children,
    onLoadSuccess,
  }: {
    children: ReactNode
    onLoadSuccess?: (d: { numPages: number }) => void
  }) => {
    onLoadSuccess?.({ numPages: 1 })
    return <div>{children}</div>
  },
  Page: ({ children }: { children?: ReactNode }) => <div>{children}</div>,
}))

const routes = [{ path: '/analyses/:analysisId', element: <AnalysisPage /> }]
const path = `/analyses/${ANALYSIS_ID}`
const url = `${env.apiBaseUrl}/api/v1/analyses/${ANALYSIS_ID}/report`

describe('DownloadReportButton', () => {
  beforeEach(() => {
    seedSession()
  })

  it('shows the download button only for completed analyses', async () => {
    server.use(
      http.get(`${env.apiBaseUrl}/api/v1/analyses/:id`, () =>
        HttpResponse.json(makeAnalysis({ status: 'running', clauses: [], figures: [] })),
      ),
    )
    renderRoutes(routes, [path])
    expect(await screen.findByText(/reading the contract/i)).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: /baixar relatório/i })).not.toBeInTheDocument()
  })

  it('downloads the PDF using the Content-Disposition filename', async () => {
    const click = vi.fn()
    const revoke = vi.spyOn(URL, 'revokeObjectURL').mockImplementation(() => undefined)
    vi.spyOn(URL, 'createObjectURL').mockReturnValue('blob:report')
    const realCreate = document.createElement.bind(document)
    vi.spyOn(document, 'createElement').mockImplementation(((tagName: string, options?: unknown) => {
      const element = realCreate(tagName, options as ElementCreationOptions)
      if (tagName === 'a') {
        element.click = click
      }
      return element
    }) as typeof document.createElement)

    server.use(
      http.get(url, () =>
        HttpResponse.arrayBuffer(new TextEncoder().encode('%PDF-1.4 report').buffer, {
          status: 200,
          headers: {
            'Content-Type': 'application/pdf',
            'Content-Disposition': 'attachment; filename="relatorio-financing.pdf"',
          },
        }),
      ),
    )
    const user = userEvent.setup()
    renderRoutes(routes, [path])
    await user.click(await screen.findByRole('button', { name: /baixar relatório/i }))
    await waitFor(() => expect(click).toHaveBeenCalled())
    expect(revoke).toHaveBeenCalled()
  })

  it('shows generating state while the request is in flight', async () => {
    let release!: (value: ArrayBuffer) => void
    const gate = new Promise<ArrayBuffer>((resolve) => {
      release = resolve
    })
    server.use(
      http.get(url, async () => {
        const body = await gate
        return HttpResponse.arrayBuffer(body, {
          headers: {
            'Content-Type': 'application/pdf',
            'Content-Disposition': 'attachment; filename="relatorio.pdf"',
          },
        })
      }),
    )
    const user = userEvent.setup()
    renderRoutes(routes, [path])
    await user.click(await screen.findByRole('button', { name: /baixar relatório/i }))
    expect(await screen.findByRole('button', { name: /gerando relatório/i })).toBeDisabled()
    release(new TextEncoder().encode('%PDF').buffer)
    await waitFor(() =>
      expect(screen.getByRole('button', { name: /baixar relatório/i })).toBeEnabled(),
    )
  })

  it('shows the 409 API message in an alert region', async () => {
    server.use(
      http.get(url, () =>
        HttpResponse.json(
          {
            error: {
              code: 'analysis_not_ready',
              message: 'A análise ainda não foi concluída.',
            },
          },
          { status: 409 },
        ),
      ),
    )
    const user = userEvent.setup()
    renderRoutes(routes, [path])
    await user.click(await screen.findByRole('button', { name: /baixar relatório/i }))
    expect(await screen.findByRole('alert')).toHaveTextContent(/ainda não foi concluída/i)
  })

  it('shows a generic API error message', async () => {
    server.use(
      http.get(url, () =>
        HttpResponse.json(
          { error: { code: 'server_error', message: 'Falha ao gerar o relatório.' } },
          { status: 500 },
        ),
      ),
    )
    const user = userEvent.setup()
    renderRoutes(routes, [path])
    await user.click(await screen.findByRole('button', { name: /baixar relatório/i }))
    expect(await screen.findByRole('alert')).toHaveTextContent(/falha ao gerar/i)
  })
})
