/**
 * Base URL da API. Sem `VITE_API_BASE_URL`, usa a mesma origem da página: em dev/preview o Vite
 * encaminha `/api` ao FastAPI (ver `vite.config.ts`), então não há CORS.
 */
export const env = {
  apiBaseUrl:
    (import.meta.env.VITE_API_BASE_URL as string | undefined) || globalThis.location.origin,
} as const
