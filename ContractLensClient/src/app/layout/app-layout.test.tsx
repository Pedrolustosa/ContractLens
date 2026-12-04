import { screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import type { RouteObject } from 'react-router-dom'
import { beforeEach, describe, expect, it } from 'vitest'

import { renderRoutes } from '@/test/render'
import { seedSession } from '@/test/session'

import { AppLayout } from './app-layout'

const layoutRoutes: RouteObject[] = [
  {
    path: '/',
    element: <AppLayout />,
    children: [{ index: true, element: <div>Home</div> }],
  },
]

describe('AppLayout', () => {
  beforeEach(() => {
    seedSession()
  })

  it('shows the fixed legal disclaimer and configured navigation items', async () => {
    renderRoutes(layoutRoutes, ['/'])

    expect(await screen.findByRole('note')).toHaveTextContent(/does not replace/i)
    const nav = screen.getAllByRole('navigation')[0]
    expect(nav).toHaveTextContent('Dashboard')
    expect(nav).toHaveTextContent('Contracts')
    expect(nav).toHaveTextContent('Upload contract')
  })

  it('collapses and expands the sidebar', async () => {
    const user = userEvent.setup()
    renderRoutes(layoutRoutes, ['/'])
    const sidebar = await screen.findByTestId('sidebar')
    expect(sidebar).toHaveAttribute('data-collapsed', 'false')

    await user.click(screen.getByRole('button', { name: /collapse sidebar/i }))
    expect(sidebar).toHaveAttribute('data-collapsed', 'true')

    await user.click(screen.getByRole('button', { name: /expand sidebar/i }))
    expect(sidebar).toHaveAttribute('data-collapsed', 'false')
  })

  it('toggles dark theme and persists the choice', async () => {
    const user = userEvent.setup()
    renderRoutes(layoutRoutes, ['/'])

    await user.click(await screen.findByRole('button', { name: /enable dark theme/i }))
    expect(document.documentElement).toHaveClass('dark')
    expect(localStorage.getItem('contractlens-layout')).toContain('dark')

    await user.click(screen.getByRole('button', { name: /enable light theme/i }))
    expect(document.documentElement).not.toHaveClass('dark')
  })
})
