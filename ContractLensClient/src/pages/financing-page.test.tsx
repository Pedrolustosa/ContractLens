import { screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { http, HttpResponse } from 'msw'
import { describe, expect, it, vi } from 'vitest'

import { env } from '@/shared/config/env'
import { ANALYSIS_ID, makeFinancing } from '@/test/factories'
import { server } from '@/test/mocks/server'
import { renderRoutes } from '@/test/render'

import { FinancingPage } from './financing-page'

vi.mock('recharts', async (importOriginal) => {
  const actual = await importOriginal<Record<string, unknown>>()
  return { ...actual, ResponsiveContainer: () => <div data-testid="chart" /> }
})

const routes = [{ path: '/analyses/:analysisId/financing', element: <FinancingPage /> }]
const path = `/analyses/${ANALYSIS_ID}/financing`

describe('FinancingPage', () => {
  it('pre-fills extracted figures and shows the original excerpt beside them', async () => {
    renderRoutes(routes, [path])

    expect(await screen.findByLabelText(/financed amount/i)).toHaveValue('300000.00')
    expect(screen.getByLabelText(/^term/i)).toHaveValue('240')
    expect(screen.getByText('The financed amount is R$ 300.000,00.')).toBeInTheDocument()
    expect(screen.getAllByText(/original excerpt \(page 1\)/i).length).toBeGreaterThan(0)
  })

  it('does not calculate without human confirmation of the figures', async () => {
    const user = userEvent.setup()
    let calls = 0
    server.use(
      http.post(`${env.apiBaseUrl}/api/v1/analyses/:id/financing`, () => {
        calls += 1
        return HttpResponse.json(makeFinancing())
      }),
    )
    renderRoutes(routes, [path])

    await user.click(await screen.findByRole('button', { name: /confirm and calculate/i }))

    expect(await screen.findByText(/confirm that you reviewed the figures/i)).toBeInTheDocument()
    expect(calls).toBe(0)
  })

  it('after confirmation shows recalculation, divergence, and chart', async () => {
    const user = userEvent.setup()
    renderRoutes(routes, [path])

    await user.click(await screen.findByLabelText(/i reviewed the figures/i))
    await user.click(screen.getByRole('button', { name: /confirm and calculate/i }))

    const result = await screen.findByRole('region', { name: /calculation result/i })
    expect(within(result).getByText('Diverges')).toBeInTheDocument()
    expect(within(result).getByText('No declared value')).toBeInTheDocument()
    expect(within(result).getByTestId('chart')).toBeInTheDocument()
  })

  it('validates extra amortization within the term', async () => {
    const user = userEvent.setup()
    renderRoutes(routes, [path])

    await user.click(await screen.findByRole('button', { name: /add/i }))
    await user.type(screen.getByLabelText(/amortization month 1/i), '999')
    await user.type(screen.getByLabelText(/amortization amount 1/i), '10000')
    await user.click(screen.getByLabelText(/i reviewed the figures/i))
    await user.click(screen.getByRole('button', { name: /confirm and calculate/i }))

    expect(await screen.findByText(/month must be within the term/i)).toBeInTheDocument()
  })
})
