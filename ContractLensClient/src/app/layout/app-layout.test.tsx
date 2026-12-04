import { screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it } from 'vitest'

import { renderRoutes } from '@/test/render'

import { routes } from '../router'

describe('AppLayout', () => {
  it('mostra o aviso legal fixo e os itens de navegação da configuração', async () => {
    renderRoutes(routes, ['/contratos'])

    expect(await screen.findByRole('note', {}, { timeout: 5000 })).toHaveTextContent(
      /não substitui/i,
    )
    const nav = screen.getAllByRole('navigation')[0]
    expect(nav).toHaveTextContent('Painel')
    expect(nav).toHaveTextContent('Contratos')
    expect(nav).toHaveTextContent('Enviar contrato')
  })

  it('recolhe e expande a sidebar', async () => {
    const user = userEvent.setup()
    renderRoutes(routes, ['/contratos'])
    const sidebar = await screen.findByTestId('sidebar')
    expect(sidebar).toHaveAttribute('data-collapsed', 'false')

    await user.click(screen.getByRole('button', { name: /recolher menu lateral/i }))
    expect(sidebar).toHaveAttribute('data-collapsed', 'true')

    await user.click(screen.getByRole('button', { name: /expandir menu lateral/i }))
    expect(sidebar).toHaveAttribute('data-collapsed', 'false')
  })

  it('alterna o tema escuro e persiste a escolha', async () => {
    const user = userEvent.setup()
    renderRoutes(routes, ['/contratos'])

    await user.click(await screen.findByRole('button', { name: /ativar tema escuro/i }))
    expect(document.documentElement).toHaveClass('dark')
    expect(localStorage.getItem('contractlens-layout')).toContain('dark')

    await user.click(screen.getByRole('button', { name: /ativar tema claro/i }))
    expect(document.documentElement).not.toHaveClass('dark')
  })
})
