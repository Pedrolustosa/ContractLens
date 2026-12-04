import createClient, { type Middleware } from 'openapi-fetch'

import { env } from '@/shared/config/env'

import type { paths } from './api/schema'
import { ApiError } from './errors'

let accessTokenProvider: () => string | null = () => null

/** Registrado pelo bootstrap (`app/providers`) para o client não depender de features. */
export function setAccessTokenProvider(provider: () => string | null): void {
  accessTokenProvider = provider
}

const middleware: Middleware = {
  onRequest({ request }) {
    const token = accessTokenProvider()
    if (token) request.headers.set('Authorization', `Bearer ${token}`)
    return request
  },
  async onResponse({ response }) {
    if (!response.ok) throw await ApiError.fromResponse(response)
    return undefined
  },
  onError() {
    return new ApiError(
      'network_error',
      'Não foi possível conectar ao servidor. Tente novamente.',
      0,
    )
  },
}

/** Cliente HTTP único, tipado a partir do OpenAPI do FastAPI (`npm run gen-api`). */
export const api = createClient<paths>({
  baseUrl: env.apiBaseUrl,
  // resolve o fetch global a cada chamada (permite interceptação em testes)
  fetch: (request) => globalThis.fetch(request),
})
api.use(middleware)

export function apiUrl(path: string): string {
  return `${env.apiBaseUrl}${path}`
}

/** O middleware lança em respostas não-OK; aqui só garantimos o tipo de `data`. */
export function unwrap<T>(data: T | undefined): T {
  if (data === undefined)
    throw new ApiError('empty_response', 'A resposta do servidor veio vazia.', 0)
  return data
}
