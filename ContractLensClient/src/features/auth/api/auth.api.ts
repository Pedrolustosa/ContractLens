import { api, unwrap } from '@/shared/lib/http'

import { useSession } from '../hooks/use-session'
import type { SessionUser } from '../types'

export const authKeys = {
  all: ['auth'] as const,
  me: () => [...authKeys.all, 'me'] as const,
}

export const getAccessToken = (): string | null => {
  const { token, expiresAt } = useSession.getState()
  if (!token) return null
  if (expiresAt !== null && expiresAt <= Date.now()) return null
  return token
}

function toUser(user: { id: string; email: string }): SessionUser {
  return { id: user.id, email: user.email }
}

export async function registerUser(input: { email: string; password: string }) {
  const { data } = await api.POST('/api/v1/auth/register', { body: input })
  return unwrap(data)
}

export async function loginUser(input: { email: string; password: string }) {
  const { data } = await api.POST('/api/v1/auth/login', { body: input })
  const session = unwrap(data)
  return {
    accessToken: session.access_token,
    expiresIn: session.expires_in,
    user: toUser(session.user),
  }
}

export async function fetchCurrentUser() {
  const { data } = await api.GET('/api/v1/auth/me')
  return toUser(unwrap(data))
}
