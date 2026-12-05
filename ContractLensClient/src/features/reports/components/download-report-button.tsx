import { FileDown } from 'lucide-react'
import { useTranslation } from 'react-i18next'

import { getErrorMessage } from '@/shared/lib/errors'
import { Button } from '@/shared/ui/button'

import { useDownloadReport } from '../api/queries'

interface DownloadReportButtonProps {
  analysisId: string
}

export function DownloadReportButton({ analysisId }: DownloadReportButtonProps) {
  const { t } = useTranslation()
  const download = useDownloadReport()

  const handleClick = () => {
    download.mutate(analysisId, {
      onSuccess: ({ blob, filename }) => {
        const url = URL.createObjectURL(blob)
        const anchor = document.createElement('a')
        anchor.href = url
        anchor.download = filename
        anchor.rel = 'noopener'
        document.body.appendChild(anchor)
        anchor.click()
        anchor.remove()
        URL.revokeObjectURL(url)
      },
    })
  }

  const label = download.isPending ? t('reports.generating') : t('reports.download')

  return (
    <div className="flex flex-col items-end gap-1.5">
      <Button
        variant="secondary"
        size="md"
        isLoading={download.isPending}
        onClick={handleClick}
        aria-label={label}
      >
        <FileDown className="size-4" aria-hidden />
        {label}
      </Button>
      {download.isError ? (
        <p role="alert" className="max-w-64 text-right text-xs text-risk-high">
          {getErrorMessage(download.error)}
        </p>
      ) : null}
    </div>
  )
}
