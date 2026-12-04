import createClient, { type Middleware } from 'openapi-fetch'

import { env } from '@/shared/config/env'

import type { paths } from './api/schema'
import { ApiError } from './errors'

let accessTokenProvider: () => string | null = () => null
let onUnauthorized: (() => void) | null = null

export function setAccessTokenProvider(provider: () => string | null): void {
  accessTokenProvider = provider
}

export function setUnauthorizedHandler(handler: (() => void) | null): void {
  onUnauthorized = handler
}

export function authHeaders(): HeadersInit {
  const token = accessTokenProvider()
  return token ? { Authorization: `Bearer ${token}` } : {}
}

function isAuthPath(url: string): boolean {
  return url.includes('/api/v1/auth/')
}

const middleware: Middleware = {
  onRequest({ request }) {
    const token = accessTokenProvider()
    if (token) request.headers.set('Authorization', `Bearer ${token}`)
    return request
  },
  async onResponse({ request, response }) {
    if (response.status === 401 && !isAuthPath(request.url)) {
      onUnauthorized?.()
    }
    if (!response.ok) throw await ApiError.fromResponse(response)
    return undefined
  },
  onError() {
    return new ApiError(
      'network_error',
      'Could not connect to the server. Please try again.',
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
    throw new ApiError('empty_response', 'The server response was empty.', 0)
  return data
}
