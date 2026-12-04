import { useSession } from '@/features/auth'

export function seedSession(email = 'user@example.com') {
  useSession.setState({
    token: 'test-token',
    expiresAt: Date.now() + 60 * 60 * 1000,
    user: { id: '11111111-1111-1111-1111-111111111111', email },
  })
}

export function clearSession() {
  useSession.setState({ token: null, expiresAt: null, user: null })
}
