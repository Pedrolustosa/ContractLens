import { api, apiUrl, unwrap } from '@/shared/lib/http'

import type { Contract } from '../types'

export const contractKeys = {
  all: ['contracts'] as const,
  list: () => [...contractKeys.all, 'list'] as const,
  detail: (id: string) => [...contractKeys.all, 'detail', id] as const,
}

export async function listContracts(): Promise<Contract[]> {
  const { data } = await api.GET('/api/v1/contracts')
  return unwrap(data)
}

export async function getContract(contractId: string): Promise<Contract> {
  const { data } = await api.GET('/api/v1/contracts/{contract_id}', {
    params: { path: { contract_id: contractId } },
  })
  return unwrap(data)
}

export async function uploadContract(file: File): Promise<Contract> {
  const { data } = await api.POST('/api/v1/contracts', {
    body: { file: file as unknown as string },
    bodySerializer: () => {
      const form = new FormData()
      form.append('file', file)
      return form
    },
  })
  return unwrap(data)
}

/** URL do PDF original (usada pelo visualizador). */
export const contractFileUrl = (contractId: string): string =>
  apiUrl(`/api/v1/contracts/${contractId}/file`)
