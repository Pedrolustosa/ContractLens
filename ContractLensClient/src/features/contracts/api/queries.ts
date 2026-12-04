import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'

import {
  contractKeys,
  type ContractsPage,
  deleteContract,
  getContract,
  listContracts,
  uploadContract,
} from './contracts.api'
import {
  listContractsParamsSchema,
  type ContractsListParams,
} from '../schemas/list-contracts.schema'

export function useContracts(params?: Partial<ContractsListParams>) {
  const parsed = listContractsParamsSchema.parse(params ?? {})
  return useQuery<ContractsPage>({
    queryKey: contractKeys.list(parsed),
    queryFn: () => listContracts(parsed),
    placeholderData: (previous) => previous,
  })
}

export function useContract(contractId: string | undefined) {
  return useQuery({
    queryKey: contractKeys.detail(contractId ?? ''),
    queryFn: () => getContract(contractId ?? ''),
    enabled: Boolean(contractId),
  })
}

export function useCreateContract() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: uploadContract,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: contractKeys.list() }),
  })
}

export function useDeleteContract() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: deleteContract,
    onSuccess: async () => {
      await queryClient.invalidateQueries({ queryKey: contractKeys.all })
      await queryClient.invalidateQueries({ queryKey: ['analyses'] })
    },
  })
}
