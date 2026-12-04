import { screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { http, HttpResponse } from 'msw'
import { beforeEach, describe, expect, it } from 'vitest'
import type { RouteObject } from 'react-router-dom'

import { env } from '@/shared/config/env'
import { api } from '@/shared/lib/http'
import { server } from '@/test/mocks/server'
import { renderRoutes } from '@/test/render'
import { clearSession, seedSession } from '@/test/session'

import { LoginForm } from './components/login-form'
import { RegisterForm } from './components/register-form'
import { RequireAuth } from './components/require-auth'
import { useSession } from './hooks/use-session'

const url = (path: string) => `${env.apiBaseUrl}${path}`

describe('auth forms', () => {
  beforeEach(() => {
    clearSession()
  })

  it('validates login fields', async () => {
    const user = userEvent.setup()
    renderRoutes([{ path: '/', element: <LoginForm /> }], ['/'])
    await user.click(screen.getByRole('button', { name: /sign in/i }))
    expect(await screen.findByText(/valid email/i)).toBeInTheDocument()
    expect(screen.getByText(/enter your password/i)).toBeInTheDocument()
  })

  it('logs in and stores the session', async () => {
    const user = userEvent.setup()
    server.use(
      http.post(url('/api/v1/auth/login'), () =>
        HttpResponse.json({
          access_token: 'tok',
          token_type: 'bearer',
          expires_in: 3600,
          user: {
            id: '11111111-1111-1111-1111-111111111111',
            email: 'ada@example.com',
            created_at: '2026-01-01T00:00:00Z',
          },
        }),
      ),
    )
    renderRoutes([{ path: '/', element: <LoginForm /> }], ['/'])
    await user.type(screen.getByLabelText(/^email$/i), 'ada@example.com')
    await user.type(screen.getByLabelText(/^password$/i), 'Password1')
    await user.click(screen.getByRole('button', { name: /sign in/i }))
    await waitFor(() => {
      expect(useSession.getState().token).toBe('tok')
      expect(useSession.getState().user?.email).toBe('ada@example.com')
    })
  })

  it('shows API error for invalid credentials', async () => {
    const user = userEvent.setup()
    server.use(
      http.post(url('/api/v1/auth/login'), () =>
        HttpResponse.json(
          { error: { code: 'invalid_credentials', message: 'E-mail ou senha inválidos' } },
          { status: 401 },
        ),
      ),
    )
    renderRoutes([{ path: '/', element: <LoginForm /> }], ['/'])
    await user.type(screen.getByLabelText(/^email$/i), 'ada@example.com')
    await user.type(screen.getByLabelText(/^password$/i), 'Password1')
    await user.click(screen.getByRole('button', { name: /sign in/i }))
    expect(await screen.findByRole('alert')).toHaveTextContent(/e-mail ou senha inválidos/i)
    await waitFor(() => expect(useSession.getState().token).toBeNull())
  })

  it('validates register confirmation', async () => {
    const user = userEvent.setup()
    renderRoutes([{ path: '/', element: <RegisterForm /> }], ['/'])
    await user.type(screen.getByLabelText(/^email$/i), 'ada@example.com')
    await user.type(screen.getByLabelText(/^password$/i), 'Password1')
    await user.type(screen.getByLabelText(/confirm password/i), 'Password2')
    await user.click(screen.getByRole('button', { name: /create account/i }))
    expect(await screen.findByText(/passwords do not match/i)).toBeInTheDocument()
  })
})

describe('auth guard and logout', () => {
  beforeEach(() => {
    clearSession()
  })

  it('redirects unauthenticated users and returns after login destination', async () => {
    const routes: RouteObject[] = [
      { path: '/entrar', element: <div>Login screen</div> },
      {
        path: '/contracts',
        element: (
          <RequireAuth>
            <div>Private</div>
          </RequireAuth>
        ),
      },
    ]
    const { router } = renderRoutes(routes, ['/contracts'])
    expect(await screen.findByText('Login screen')).toBeInTheDocument()
    expect(router.state.location.pathname).toBe('/entrar')
    expect(router.state.location.state).toEqual({ from: '/contracts' })
  })

  it('clears session on logout', () => {
    seedSession('ada@example.com')
    useSession.getState().signOut()
    expect(useSession.getState().token).toBeNull()
    expect(useSession.getState().user).toBeNull()
  })

  it('clears session when a protected call returns 401', async () => {
    seedSession()
    server.use(
      http.get(url('/api/v1/contracts'), () =>
        HttpResponse.json(
          { error: { code: 'unauthorized', message: 'Authentication required.' } },
          { status: 401 },
        ),
      ),
    )
    let cleared = false
    const { setUnauthorizedHandler } = await import('@/shared/lib/http')
    setUnauthorizedHandler(() => {
      useSession.getState().signOut()
      cleared = true
    })
    await expect(api.GET('/api/v1/contracts')).rejects.toBeTruthy()
    expect(cleared).toBe(true)
    expect(useSession.getState().token).toBeNull()
    setUnauthorizedHandler(null)
  })
})
