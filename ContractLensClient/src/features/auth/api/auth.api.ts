import { useSession } from '../hooks/use-session'

export const getAccessToken = (): string | null => useSession.getState().token
