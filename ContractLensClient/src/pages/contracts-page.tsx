import { FileText, Upload } from 'lucide-react'
import { useTranslation } from 'react-i18next'
import { Link } from 'react-router-dom'

import {
  ContractAnalysisAction,
  ContractAnalysisStatus,
  useAnalyses,
  type AnalysisSummary,
} from '@/features/analysis'
import { ContractTable, useContracts, useDeleteContract } from '@/features/contracts'
import { getErrorMessage } from '@/shared/lib/errors'
import { Alert } from '@/shared/ui/alert'
import { linkButtonClassName } from '@/shared/ui/button-styles'
import { Card, CardHeader } from '@/shared/ui/card'
import { EmptyState } from '@/shared/ui/empty-state'
import { Skeleton } from '@/shared/ui/skeleton'

function indexLatestAnalysisByContract(analyses: AnalysisSummary[]) {
  const latestByContract = new Map<string, AnalysisSummary>()
  for (const analysis of analyses) {
    if (!latestByContract.has(analysis.contract_id)) {
      latestByContract.set(analysis.contract_id, analysis)
    }
  }
  return latestByContract
}

export function ContractsPage() {
  const { t } = useTranslation()
  const contracts = useContracts()
  const analyses = useAnalyses()
  const removeContract = useDeleteContract()

  if (contracts.isPending || analyses.isPending) {
    return (
      <div className="mx-auto max-w-5xl">
        <Skeleton className="h-72" />
      </div>
    )
  }
  if (contracts.isError || analyses.isError) {
    return (
      <Alert tone="error" title={t('contracts.loadError')}>
        {getErrorMessage(contracts.error ?? analyses.error)}
      </Alert>
    )
  }

  const latestByContract = indexLatestAnalysisByContract(analyses.data)

  return (
    <div className="mx-auto max-w-5xl">
      <Card>
        <CardHeader
          title={t('contracts.title')}
          description={t('contracts.description')}
          action={
            <Link to="/upload" className={linkButtonClassName('primary', 'sm')}>
              <Upload className="size-4" aria-hidden />
              {t('nav.upload')}
            </Link>
          }
        />
        {contracts.data.length === 0 ? (
          <EmptyState
            icon={FileText}
            title={t('contracts.empty')}
            action={
              <Link to="/upload" className={linkButtonClassName('primary', 'md')}>
                {t('nav.upload')}
              </Link>
            }
          />
        ) : (
          <ContractTable
            contracts={contracts.data}
            renderStatus={(contract) => (
              <ContractAnalysisStatus latest={latestByContract.get(contract.id)} />
            )}
            renderActions={(contract) => (
              <ContractAnalysisAction
                contractId={contract.id}
                latest={latestByContract.get(contract.id)}
                onDelete={(id) => removeContract.mutate(id)}
                isDeleting={removeContract.isPending}
                deleteError={removeContract.isError ? getErrorMessage(removeContract.error) : null}
              />
            )}
          />
        )}
      </Card>
    </div>
  )
}
