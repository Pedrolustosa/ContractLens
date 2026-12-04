import { ApiError } from '@/shared/lib/errors'
import { api, unwrap } from '@/shared/lib/http'

import type { Financing, FinancingRequest } from '../types'

export const financingKeys = {
  detail: (analysisId: string) => ['financing', analysisId] as const,
}

/** Retorna `null` quando ainda não há números confirmados para a análise. */
export async function getFinancing(analysisId: string): Promise<Financing | null> {
  try {
    const { data } = await api.GET('/api/v1/analyses/{analysis_id}/financing', {
      params: { path: { analysis_id: analysisId } },
    })
    return unwrap(data)
  } catch (error) {
    if (error instanceof ApiError && error.status === 404) return null
    throw error
  }
}

export async function calculateFinancing(
  analysisId: string,
  body: FinancingRequest,
): Promise<Financing> {
  const { data } = await api.POST('/api/v1/analyses/{analysis_id}/financing', {
    params: { path: { analysis_id: analysisId } },
    body,
  })
  return unwrap(data)
}
