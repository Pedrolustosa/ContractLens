import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'

import { calculateFinancing, financingKeys, getFinancing } from './financing.api'
import type { FinancingRequest } from '../types'

export function useFinancing(analysisId: string | undefined) {
  return useQuery({
    queryKey: financingKeys.detail(analysisId ?? ''),
    queryFn: () => getFinancing(analysisId ?? ''),
    enabled: Boolean(analysisId),
  })
}

export function useCalculateFinancing(analysisId: string) {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (body: FinancingRequest) => calculateFinancing(analysisId, body),
    onSuccess: (result) => queryClient.setQueryData(financingKeys.detail(analysisId), result),
  })
}
