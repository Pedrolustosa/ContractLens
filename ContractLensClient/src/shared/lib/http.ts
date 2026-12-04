import createClient, { type Middleware } from 'openapi-fetch'

import { env } from '@/shared/config/env'

import type { paths } from './api/schema'
import { ApiError } from './errors'

let accessTokenProvider: () => string | null = () => null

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

export const api = createClient<paths>({
  baseUrl: env.apiBaseUrl,

  fetch: (request) => globalThis.fetch(request),
})
api.use(middleware)

export function apiUrl(path: string): string {
  return `${env.apiBaseUrl}${path}`
}

export function unwrap<T>(data: T | undefined): T {
  if (data === undefined)
    throw new ApiError('empty_response', 'A resposta do servidor veio vazia.', 0)
  return data
}
