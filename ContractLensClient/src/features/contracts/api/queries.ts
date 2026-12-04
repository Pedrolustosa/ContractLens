import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'

import { contractKeys, getContract, listContracts, uploadContract } from './contracts.api'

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
