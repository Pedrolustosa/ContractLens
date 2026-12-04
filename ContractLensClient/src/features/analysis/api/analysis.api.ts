import { api, unwrap } from '@/shared/lib/http'

import type { Analysis, AnalysisSummary } from '../types'

export const analysisKeys = {
  all: ['analyses'] as const,
  list: (contractId?: string) => [...analysisKeys.all, 'list', contractId ?? 'all'] as const,
  detail: (id: string) => [...analysisKeys.all, 'detail', id] as const,
}

export async function startAnalysis(contractId: string): Promise<Analysis> {
  const { data } = await api.POST('/api/v1/contracts/{contract_id}/analyses', {
    params: { path: { contract_id: contractId } },
  })
  return unwrap(data)
}

export async function getAnalysis(analysisId: string): Promise<Analysis> {
  const { data } = await api.GET('/api/v1/analyses/{analysis_id}', {
    params: { path: { analysis_id: analysisId } },
  })
  return unwrap(data)
}

export async function listAnalyses(contractId?: string): Promise<AnalysisSummary[]> {
  const { data } = await api.GET('/api/v1/analyses', {
    params: { query: contractId ? { contract_id: contractId } : {} },
  })
  return unwrap(data)
}
