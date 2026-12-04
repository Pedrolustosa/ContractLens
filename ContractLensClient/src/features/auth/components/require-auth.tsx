import { Navigate, useLocation } from 'react-router-dom'

import { useIsAuthenticated } from '../hooks/use-session'

export function RequireAuth({ children }: { children: React.ReactNode }) {
  const authenticated = useIsAuthenticated()
  const location = useLocation()
  if (!authenticated) {
    const from = `${location.pathname}${location.search}`
    return <Navigate to="/entrar" replace state={{ from }} />
  }
  return children
}

export function RedirectIfAuthenticated({ children }: { children: React.ReactNode }) {
  const authenticated = useIsAuthenticated()
  if (authenticated) return <Navigate to="/" replace />
  return children
}
