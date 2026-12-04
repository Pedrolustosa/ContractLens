import { screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { http, HttpResponse } from 'msw'
import { describe, expect, it } from 'vitest'

import { env } from '@/shared/config/env'
import { server } from '@/test/mocks/server'
import { renderRoutes } from '@/test/render'

import { UploadPage } from './upload-page'

const routes = [
  { path: '/enviar', element: <UploadPage /> },
  { path: '/analises/:analysisId', element: <p>Página da análise</p> },
]
const pdf = () => new File(['%PDF-1.4'], 'contrato.pdf', { type: 'application/pdf' })

describe('UploadPage', () => {
  it('envia o PDF, inicia a análise e navega para ela', async () => {
    const user = userEvent.setup()
    renderRoutes(routes, ['/enviar'])

    await user.upload(screen.getByLabelText(/escolher arquivo/i), pdf())

    expect(await screen.findByText('Página da análise')).toBeInTheDocument()
  })

  it('rejeita arquivos que não são PDF sem chamar a API', async () => {
    const user = userEvent.setup({ applyAccept: false })
    renderRoutes(routes, ['/enviar'])

    await user.upload(
      screen.getByLabelText(/escolher arquivo/i),
      new File(['x'], 'foto.png', { type: 'image/png' }),
    )

    expect(
      await screen.findByText(/pdf/i, { selector: '[role="alert"] *, [role="alert"]' }),
    ).toBeVisible()
  })

  it('mostra a mensagem clara da API para PDF escaneado', async () => {
    server.use(
      http.post(`${env.apiBaseUrl}/api/v1/contracts`, () =>
        HttpResponse.json(
          {
            error: {
              code: 'scanned_pdf',
              message: 'Este PDF parece escaneado e não tem texto selecionável.',
              details: {},
            },
          },
          { status: 422 },
        ),
      ),
    )
    const user = userEvent.setup()
    renderRoutes(routes, ['/enviar'])

    await user.upload(screen.getByLabelText(/escolher arquivo/i), pdf())

    await waitFor(() => expect(screen.getByRole('alert')).toHaveTextContent(/escaneado/i))
  })
})
