import { Eye, ScanSearch, Trash2 } from 'lucide-react'
import { useTranslation } from 'react-i18next'
import { Link, useNavigate } from 'react-router-dom'

import { getErrorMessage } from '@/shared/lib/errors'
import { Button } from '@/shared/ui/button'
import { linkButtonClassName } from '@/shared/ui/button-styles'

import { useStartAnalysis } from '../api/queries'
import type { AnalysisSummary } from '../types'
import { StatusBadge } from './status-badge'

interface ContractAnalysisActionProps {
  contractId: string
  latest?: AnalysisSummary
  onDelete: (contractId: string) => void
  isDeleting?: boolean
  deleteError?: string | null
}

export function ContractAnalysisStatus({ latest }: { latest?: AnalysisSummary }) {
  const { t } = useTranslation()
  if (!latest) {
    return (
      <span className="inline-flex items-center rounded-md bg-surface-muted px-2 py-1 text-xs text-fg-muted">
        {t('contracts.notAnalyzed')}
      </span>
    )
  }
  return <StatusBadge status={latest.status} />
}

export function ContractAnalysisAction({
  contractId,
  latest,
  onDelete,
  isDeleting = false,
  deleteError = null,
}: ContractAnalysisActionProps) {
  const { t } = useTranslation()
  const navigate = useNavigate()
  const start = useStartAnalysis()

  const handleDelete = () => {
    const confirmed = window.confirm(t('contracts.deleteConfirm'))
    if (!confirmed) return
    onDelete(contractId)
  }

  if (latest) {
    return (
      <div className="flex items-center gap-1.5">
        <Link
          to={`/analyses/${latest.id}`}
          aria-label={t('contracts.viewAnalysis')}
          title={t('contracts.viewAnalysis')}
          className={linkButtonClassName('secondary', 'icon')}
        >
          <Eye className="size-3.5" aria-hidden />
        </Link>
        <Button
          variant="danger"
          size="icon"
          aria-label={t('contracts.delete')}
          title={t('contracts.delete')}
          isLoading={isDeleting}
          onClick={handleDelete}
        >
          <Trash2 className="size-3.5" aria-hidden />
        </Button>
      </div>
    )
  }

  return (
    <div className="flex flex-col items-end gap-1.5">
      <div className="flex items-center gap-1.5">
        <Button
          size="icon"
          aria-label={t('contracts.analyze')}
          title={t('contracts.analyze')}
          isLoading={start.isPending}
          onClick={() =>
            start.mutate(contractId, {
              onSuccess: (analysis) => void navigate(`/analyses/${analysis.id}`),
            })
          }
        >
          <ScanSearch className="size-3.5" aria-hidden />
        </Button>
        <Button
          variant="danger"
          size="icon"
          aria-label={t('contracts.delete')}
          title={t('contracts.delete')}
          isLoading={isDeleting}
          onClick={handleDelete}
        >
          <Trash2 className="size-3.5" aria-hidden />
        </Button>
      </div>
      {(start.isError || deleteError) && (
        <span className="max-w-40 text-right text-xs text-risk-high">
          {deleteError ?? getErrorMessage(start.error)}
        </span>
      )}
    </div>
  )
}
