import { create } from 'zustand'
import { persist } from 'zustand/middleware'

import { persistedSessionSchema } from '../schemas/session.schema'
import type { SessionUser } from '../types'

/** Sessão local. A API ainda não tem autenticação: o usuário padrão é um placeholder. */
export const DEFAULT_USER: SessionUser = {
  name: 'Usuário ContractLens',
  email: 'usuario@contractlens.local',
  permissions: ['*'],
}

interface SessionState {
  user: SessionUser | null
  token: string | null
  signOut: () => void
  signInAsDefault: () => void
}

export const useSession = create<SessionState>()(
  persist(
    (set) => ({
      user: DEFAULT_USER,
      token: null,
      signOut: () => set({ user: null, token: null }),
      signInAsDefault: () => set({ user: DEFAULT_USER }),
    }),
    {
      name: 'contractlens-session',
      partialize: ({ user, token }) => ({ user, token }),
      merge: (persisted, current) => {
        const parsed = persistedSessionSchema.safeParse(persisted)
        return parsed.success ? { ...current, ...parsed.data } : current
      },
    },
  ),
)

/** Permissão simples: `*` libera tudo; itens sem permissão são públicos. */
export function useCan(permission?: string): boolean {
  const permissions = useSession((state) => state.user?.permissions)
  if (!permission) return true
  return Boolean(permissions && (permissions.includes('*') || permissions.includes(permission)))
}
