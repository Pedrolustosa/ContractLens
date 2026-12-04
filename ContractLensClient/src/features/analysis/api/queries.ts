import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'

import { analysisKeys, getAnalysis, listAnalyses, startAnalysis } from './analysis.api'

const POLL_INTERVAL_MS = 1500

/** Consulta a análise e, enquanto o job está em andamento, repete até concluir ou falhar. */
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

export function useAnalyses(contractId?: string) {
  return useQuery({
    queryKey: analysisKeys.list(contractId),
    queryFn: () => listAnalyses(contractId),
  })
}

export function useStartAnalysis() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: startAnalysis,
    onSuccess: (analysis) => {
      queryClient.setQueryData(analysisKeys.detail(analysis.id), analysis)
      return queryClient.invalidateQueries({ queryKey: analysisKeys.all })
    },
  })
}
