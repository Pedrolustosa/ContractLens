import { useMutation } from '@tanstack/react-query'

import { downloadAnalysisReport } from './reports.api'

export function useDownloadReport() {
  return useMutation({
    mutationFn: downloadAnalysisReport,
  })
}
