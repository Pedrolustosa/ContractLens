import { QueryClient } from '@tanstack/react-query'

import { ApiError } from '@/shared/lib/errors'

export function createQueryClient(): QueryClient {
  return new QueryClient({
    defaultOptions: {
      queries: {
        staleTime: 15_000,
        refetchOnWindowFocus: false,
        retry: (failureCount, error) =>
          !(error instanceof ApiError && error.status >= 400 && error.status < 500) &&
          failureCount < 2,
      },
      mutations: {
        throwOnError: false,
      },
    },
  })
}

export const queryClient = createQueryClient()
