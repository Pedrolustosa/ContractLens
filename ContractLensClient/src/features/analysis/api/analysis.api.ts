import { api, unwrap } from '@/shared/lib/http'

import type { ListAnalysesParams } from '../schemas/list-analyses.schema'
import type { Analysis, AnalysisSummary } from '../types'

export const analysisKeys = {
  all: ['analyses'] as const,
  list: (params?: ListAnalysesParams) => [...analysisKeys.all, 'list', params ?? {}] as const,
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

export interface AnalysesPage {
  items: AnalysisSummary[]
  total: number
  page: number
  page_size: number
}

export async function listAnalyses(params: ListAnalysesParams): Promise<AnalysesPage> {
  const contract_ids = params.contract_ids?.join(',')
  const { data } = await api.GET('/api/v1/analyses', {
    params: {
      query: {
        contract_ids,
        status: params.status,
        has_high_risk: params.has_high_risk,
        page: params.page,
        page_size: params.page_size,
      },
    },
  })
  return unwrap(data)
}
