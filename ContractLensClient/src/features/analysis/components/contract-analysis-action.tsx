import { useTranslation } from 'react-i18next'
import { useNavigate } from 'react-router-dom'

import { getErrorMessage } from '@/shared/lib/errors'
import { Button } from '@/shared/ui/button'

import { useStartAnalysis } from '../api/queries'
import type { AnalysisSummary } from '../types'
import { StatusBadge } from './status-badge'

interface ContractAnalysisActionProps {
  contractId: string

  latest?: AnalysisSummary
}

export function ContractAnalysisStatus({ latest }: { latest?: AnalysisSummary }) {
  const { t } = useTranslation()
  if (!latest) return <span className="text-xs text-fg-muted">{t('contracts.notAnalyzed')}</span>
  return <StatusBadge status={latest.status} />
}

export function ContractAnalysisAction({ contractId, latest }: ContractAnalysisActionProps) {
  const { t } = useTranslation()
  const navigate = useNavigate()
  const start = useStartAnalysis()

  if (latest) {
    return (
      <Button variant="secondary" size="sm" onClick={() => void navigate(`/analyses/${latest.id}`)}>
        {t('contracts.viewAnalysis')}
      </Button>
    )
  }
  return (
    <div className="flex flex-col items-end gap-1">
      <Button
        size="sm"
        isLoading={start.isPending}
        onClick={() =>
          start.mutate(contractId, {
            onSuccess: (analysis) => void navigate(`/analyses/${analysis.id}`),
          })
        }
      >
        {t('contracts.analyze')}
      </Button>
      {start.isError && (
        <span className="text-xs text-risk-high">{getErrorMessage(start.error)}</span>
      )}
    </div>
  )
}
