import { useQuery } from '@tanstack/react-query'
import { useEffect, useMemo } from 'react'

import { getErrorMessage } from '@/shared/lib/errors'

import { contractKeys, fetchContractFile } from '../api/contracts.api'

export function useContractFile(contractId: string | undefined) {
  const query = useQuery({
    queryKey: [...contractKeys.detail(contractId ?? ''), 'file'],
    queryFn: () => fetchContractFile(contractId ?? ''),
    enabled: Boolean(contractId),
    staleTime: Infinity,
  })

  const fileUrl = useMemo(() => {
    if (!query.data) return null
    return URL.createObjectURL(query.data)
  }, [query.data])

  useEffect(
    () => () => {
      if (fileUrl) URL.revokeObjectURL(fileUrl)
    },
    [fileUrl],
  )

  return {
    fileUrl,
    error: query.error ? getErrorMessage(query.error) : null,
    isLoading: query.isPending && !fileUrl,
  }
}
