import { Eye, ScanSearch, Trash2 } from 'lucide-react'
import { useTranslation } from 'react-i18next'

import { Button } from '@/shared/ui/button'
import type { AnalysisSummary } from '../types'
import { StatusBadge } from './status-badge'

interface ContractAnalysisActionProps {
  contractId: string
  latest?: AnalysisSummary
  onView?: (analysisId: string) => void
  onReanalyze: (contractId: string) => void
  onDelete: (contractId: string) => void
  isReanalyzing?: boolean
  isDeleting?: boolean
  deleteError?: string | null
  reanalyzeError?: string | null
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
  onView,
  onReanalyze,
  onDelete,
  isReanalyzing = false,
  isDeleting = false,
  deleteError = null,
  reanalyzeError = null,
}: ContractAnalysisActionProps) {
  const { t } = useTranslation()
  const hasView = Boolean(latest && onView)

  return (
    <div className="flex flex-col items-end gap-1.5">
      <div className="flex items-center gap-1.5">
        {hasView ? (
          <Button
            variant="secondary"
            size="icon"
            aria-label={t('contracts.viewAnalysis')}
            title={t('contracts.viewAnalysis')}
            onClick={() => onView?.(latest!.id)}
          >
            <Eye className="size-3.5" aria-hidden />
          </Button>
        ) : null}
        <Button
          variant="primary"
          size="icon"
          aria-label={t('contracts.reanalyze')}
          title={t('contracts.reanalyze')}
          isLoading={isReanalyzing}
          onClick={() => onReanalyze(contractId)}
        >
          <ScanSearch className="size-3.5" aria-hidden />
        </Button>
        <Button
          variant="danger"
          size="icon"
          aria-label={t('contracts.delete')}
          title={t('contracts.delete')}
          isLoading={isDeleting}
          onClick={() => onDelete(contractId)}
        >
          <Trash2 className="size-3.5" aria-hidden />
        </Button>
      </div>
      {(reanalyzeError || deleteError) && (
        <span className="max-w-40 text-right text-xs text-risk-high">
          {reanalyzeError ?? deleteError}
        </span>
      )}
    </div>
  )
}
