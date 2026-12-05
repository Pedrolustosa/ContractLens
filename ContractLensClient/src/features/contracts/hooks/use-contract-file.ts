import { useQuery } from '@tanstack/react-query'
import { useEffect, useState } from 'react'

import { getErrorMessage } from '@/shared/lib/errors'

import { contractKeys, fetchContractFile } from '../api/contracts.api'

export function useContractFile(contractId: string | undefined) {
  const query = useQuery({
    queryKey: [...contractKeys.detail(contractId ?? ''), 'file'],
    queryFn: () => fetchContractFile(contractId ?? ''),
    enabled: Boolean(contractId),
    staleTime: Infinity,
  })
  const [fileUrl, setFileUrl] = useState<string | null>(null)

  useEffect(() => {
    if (!query.data) {
      setFileUrl(null)
      return
    }
    const url = URL.createObjectURL(query.data)
    setFileUrl(url)
    return () => URL.revokeObjectURL(url)
  }, [query.data])

  return {
    fileUrl,
    error: query.error ? getErrorMessage(query.error) : null,
    isLoading: query.isPending && !fileUrl,
  }
}
