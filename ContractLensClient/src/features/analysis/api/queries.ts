import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'

import { ApiError } from '@/shared/lib/errors'

import {
  analysisKeys,
  type AnalysesPage,
  getAnalysis,
  listAnalyses,
  startAnalysis,
} from './analysis.api'
import {
  listAnalysesParamsSchema,
  type ListAnalysesParams,
} from '../schemas/list-analyses.schema'

const POLL_INTERVAL_MS = 1500

export function useAnalysis(analysisId: string | undefined) {
  return useQuery({
    queryKey: analysisKeys.detail(analysisId ?? ''),
    queryFn: () => getAnalysis(analysisId ?? ''),
    enabled: Boolean(analysisId),
    refetchInterval: (query) => {
      const status = query.state.data?.status
      return status === 'pending' || status === 'running' ? POLL_INTERVAL_MS : false
    },
  })
}

export function useAnalyses(params?: Partial<ListAnalysesParams>) {
  const parsed = listAnalysesParamsSchema.parse(params ?? {})
  return useQuery<AnalysesPage>({
    queryKey: analysisKeys.list(parsed),
    queryFn: () => listAnalyses(parsed),
  })
}

export function useStartAnalysis() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: startAnalysis,
    onError: (error) => {
      if (error instanceof ApiError && error.status === 409) return
    },
    onSuccess: (analysis) => {
      queryClient.setQueryData(analysisKeys.detail(analysis.id), analysis)
      return queryClient.invalidateQueries({ queryKey: analysisKeys.all })
    },
  })
}
