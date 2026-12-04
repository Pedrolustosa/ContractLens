export interface SessionUser {
  id: string
  email: string
}

export interface AuthSession {
  accessToken: string
  expiresAt: number
  user: SessionUser
}
