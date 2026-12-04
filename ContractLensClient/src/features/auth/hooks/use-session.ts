import { create } from 'zustand'
import { persist } from 'zustand/middleware'

import { persistedSessionSchema } from '../schemas/session.schema'
import type { SessionUser } from '../types'

interface SessionState {
  user: SessionUser | null
  token: string | null
  expiresAt: number | null
  signIn: (input: { token: string; expiresIn: number; user: SessionUser }) => void
  signOut: () => void
}

export const useSession = create<SessionState>()(
  persist(
    (set) => ({
      user: null,
      token: null,
      expiresAt: null,
      signIn: ({ token, expiresIn, user }) =>
        set({
          token,
          user,
          expiresAt: Date.now() + expiresIn * 1000,
        }),
      signOut: () => set({ user: null, token: null, expiresAt: null }),
    }),
    {
      name: 'contractlens-session',
      partialize: ({ user, token, expiresAt }) => ({ user, token, expiresAt }),
      merge: (persisted, current) => {
        const parsed = persistedSessionSchema.safeParse(persisted)
        return parsed.success ? { ...current, ...parsed.data } : current
      },
    },
  ),
)

export function useIsAuthenticated(): boolean {
  return Boolean(useSession((state) => state.token && state.user))
}

export function useCan(permission?: string): boolean {
  void permission
  return useIsAuthenticated()
}
