import { useSession } from '../hooks/use-session'

/** Fornece o token ao cliente HTTP (registrado em `app/providers`). */
export const getAccessToken = (): string | null => useSession.getState().token
