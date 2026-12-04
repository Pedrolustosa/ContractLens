import { screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { http, HttpResponse } from 'msw'
import { describe, expect, it, vi } from 'vitest'

import { env } from '@/shared/config/env'
import { ANALYSIS_ID, makeFinancing } from '@/test/factories'
import { server } from '@/test/mocks/server'
import { renderRoutes } from '@/test/render'

import { FinancingPage } from './financing-page'

// ResponsiveContainer não mede nada no jsdom
vi.mock('recharts', async (importOriginal) => {
  const actual = await importOriginal<Record<string, unknown>>()
  return { ...actual, ResponsiveContainer: () => <div data-testid="chart" /> }
})

const routes = [{ path: '/analises/:analysisId/financiamento', element: <FinancingPage /> }]
const path = `/analises/${ANALYSIS_ID}/financiamento`

describe('FinancingPage', () => {
  it('pré-preenche os números extraídos e mostra o trecho original ao lado', async () => {
    renderRoutes(routes, [path])

    expect(await screen.findByLabelText(/valor financiado/i)).toHaveValue('300000.00')
    expect(screen.getByLabelText(/prazo/i)).toHaveValue('240')
    expect(screen.getByText('O valor financiado é de R$ 300.000,00.')).toBeInTheDocument()
    expect(screen.getAllByText(/trecho original \(página 1\)/i).length).toBeGreaterThan(0)
  })

  it('não calcula sem a confirmação humana dos números', async () => {
    const user = userEvent.setup()
    let calls = 0
    server.use(
      http.post(`${env.apiBaseUrl}/api/v1/analyses/:id/financing`, () => {
        calls += 1
        return HttpResponse.json(makeFinancing())
      }),
    )
    renderRoutes(routes, [path])

    await user.click(await screen.findByRole('button', { name: /confirmar e calcular/i }))

    expect(await screen.findByText(/confirme que revisou os números/i)).toBeInTheDocument()
    expect(calls).toBe(0)
  })

  it('após confirmar, mostra o recálculo, a divergência e o gráfico', async () => {
    const user = userEvent.setup()
    renderRoutes(routes, [path])

    await user.click(await screen.findByLabelText(/revisei os números/i))
    await user.click(screen.getByRole('button', { name: /confirmar e calcular/i }))

    const result = await screen.findByRole('region', { name: /resultado do cálculo/i })
    expect(within(result).getByText('Divergente')).toBeInTheDocument()
    expect(within(result).getByText('Sem valor declarado')).toBeInTheDocument()
    expect(within(result).getByTestId('chart')).toBeInTheDocument()
  })

  it('valida a amortização extra dentro do prazo', async () => {
    const user = userEvent.setup()
    renderRoutes(routes, [path])

    await user.click(await screen.findByRole('button', { name: /adicionar/i }))
    await user.type(screen.getByLabelText(/mês da amortização 1/i), '999')
    await user.type(screen.getByLabelText(/valor da amortização 1/i), '10000')
    await user.click(screen.getByLabelText(/revisei os números/i))
    await user.click(screen.getByRole('button', { name: /confirmar e calcular/i }))

    expect(await screen.findByText(/mês dentro do prazo/i)).toBeInTheDocument()
  })
})
