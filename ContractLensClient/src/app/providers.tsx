import { QueryClientProvider } from '@tanstack/react-query'
import type { ReactNode } from 'react'

import { getAccessToken } from '@/features/auth'
import { setAccessTokenProvider } from '@/shared/lib/http'

import { queryClient } from './query-client'

setAccessTokenProvider(getAccessToken)

export function Providers({ children }: { children: ReactNode }) {
  return <QueryClientProvider client={queryClient}>{children}</QueryClientProvider>
}
