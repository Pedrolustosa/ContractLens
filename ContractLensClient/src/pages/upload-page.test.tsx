import { screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { http, HttpResponse } from 'msw'
import { describe, expect, it } from 'vitest'

import { env } from '@/shared/config/env'
import { server } from '@/test/mocks/server'
import { renderRoutes } from '@/test/render'

import { UploadPage } from './upload-page'

const routes = [
  { path: '/upload', element: <UploadPage /> },
  { path: '/analyses/:analysisId', element: <p>Analysis page</p> },
]

const pdf = () => new File(['%PDF-1.4'], 'contract.pdf', { type: 'application/pdf' })

describe('UploadPage', () => {
  it('uploads the PDF, starts analysis, and navigates to it', async () => {
    const user = userEvent.setup()
    renderRoutes(routes, ['/upload'])

    await user.upload(screen.getByLabelText(/choose file/i), pdf())

    expect(await screen.findByText('Analysis page')).toBeInTheDocument()
  })

  it('rejects non-PDF files without calling the API', async () => {
    const user = userEvent.setup({ applyAccept: false })
    renderRoutes(routes, ['/upload'])

    await user.upload(
      screen.getByLabelText(/choose file/i),
      new File(['x'], 'photo.png', { type: 'image/png' }),
    )

    expect(
      await screen.findByText(/pdf/i, { selector: '[role="alert"] *, [role="alert"]' }),
    ).toBeVisible()
  })

  it('shows the server error for a scanned PDF', async () => {
    server.use(
      http.post(`${env.apiBaseUrl}/api/v1/contracts`, () =>
        HttpResponse.json(
          {
            error: {
              code: 'scanned_pdf',
              message: 'This PDF looks scanned and has no selectable text.',
            },
          },
          { status: 400 },
        ),
      ),
    )
    const user = userEvent.setup()
    renderRoutes(routes, ['/upload'])

    await user.upload(screen.getByLabelText(/choose file/i), pdf())
    expect(await screen.findByText(/looks scanned/i)).toBeInTheDocument()
  })
})
