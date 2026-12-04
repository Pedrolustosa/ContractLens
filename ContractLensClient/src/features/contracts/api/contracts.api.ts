import { ApiError } from '@/shared/lib/errors'
import { api, apiUrl, authHeaders, unwrap } from '@/shared/lib/http'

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
