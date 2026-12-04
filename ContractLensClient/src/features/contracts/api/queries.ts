import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'

import {
  contractKeys,
  deleteContract,
  getContract,
  listContracts,
  uploadContract,
} from './contracts.api'

export function useContracts() {
  return useQuery({ queryKey: contractKeys.list(), queryFn: listContracts })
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
