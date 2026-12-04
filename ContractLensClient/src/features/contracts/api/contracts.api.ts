import { ApiError } from '@/shared/lib/errors'
import { api, apiUrl, authHeaders, unwrap } from '@/shared/lib/http'

import type { ContractsListParams } from '../schemas/list-contracts.schema'
import type { Contract } from '../types'

export const contractKeys = {
  all: ['contracts'] as const,
  list: (params?: ContractsListParams) => [...contractKeys.all, 'list', params ?? {}] as const,
  detail: (id: string) => [...contractKeys.all, 'detail', id] as const,
}

export interface ContractsPage {
  items: Contract[]
  total: number
  page: number
  page_size: number
}

export async function listContracts(params: ContractsListParams): Promise<ContractsPage> {
  const { data } = await api.GET('/api/v1/contracts', {
    params: {
      query: {
        search: params.search || undefined,
        sort: params.sort,
        page: params.page,
        page_size: params.page_size,
      },
    },
  })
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

export const contractFileUrl = (contractId: string): string =>
  apiUrl(`/api/v1/contracts/${contractId}/file`)

export async function fetchContractFile(contractId: string): Promise<Blob> {
  const response = await fetch(contractFileUrl(contractId), { headers: authHeaders() })
  if (!response.ok) throw await ApiError.fromResponse(response)
  return response.blob()
}

export async function deleteContract(contractId: string): Promise<void> {
  const response = await fetch(apiUrl(`/api/v1/contracts/${contractId}`), {
    method: 'DELETE',
    headers: authHeaders(),
  })
  if (!response.ok) throw await ApiError.fromResponse(response)
}
