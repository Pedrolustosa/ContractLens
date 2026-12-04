import { FileSearch, ShieldAlert, Files, Upload } from 'lucide-react'
import { useTranslation } from 'react-i18next'
import { Link } from 'react-router-dom'

import { contractTypeLabel, StatusBadge, useAnalyses } from '@/features/analysis'
import { useContracts } from '@/features/contracts'
import { getErrorMessage } from '@/shared/lib/errors'
import { formatDate } from '@/shared/lib/format'
import { Alert } from '@/shared/ui/alert'
import { Card, CardHeader } from '@/shared/ui/card'
import { Spinner } from '@/shared/ui/spinner'

function Kpi({ icon: Icon, label, value }: { icon: typeof Files; label: string; value: number }) {
  return (
    <Card className="flex items-center gap-4 p-5">
      <span className="inline-flex size-11 items-center justify-center rounded-lg bg-brand-100 text-brand-700 dark:bg-brand-500/20 dark:text-brand-200">
        <Icon className="size-5" aria-hidden />
      </span>
      <div>
        <p className="text-2xl font-semibold">{value}</p>
        <p className="text-sm text-fg-muted">{label}</p>
      </div>
    </Card>
  )
}

export function DashboardPage() {
  const { t } = useTranslation()
  const contracts = useContracts()
  const analyses = useAnalyses()

  if (contracts.isPending || analyses.isPending) return <Spinner />
  if (contracts.isError || analyses.isError) {
    return (
      <Alert tone="error" title={t('dashboard.loadError')}>
        {getErrorMessage(contracts.error ?? analyses.error)}
      </Alert>
    )
  }

  const filenames = new Map(contracts.data.map((contract) => [contract.id, contract.filename]))
  const completed = analyses.data.filter((analysis) => analysis.status === 'completed')
  const highRisk = completed.reduce((total, analysis) => total + analysis.high_risk_count, 0)

  return (
    <div className="mx-auto flex max-w-5xl flex-col gap-6">
      <section aria-label={t('dashboard.metrics')} className="grid gap-4 sm:grid-cols-3">
        <Kpi icon={Files} label={t('dashboard.uploadedContracts')} value={contracts.data.length} />
        <Kpi icon={FileSearch} label={t('dashboard.completedAnalyses')} value={completed.length} />
        <Kpi icon={ShieldAlert} label={t('dashboard.highRiskClauses')} value={highRisk} />
      </section>

      <Card>
        <CardHeader
          title={t('dashboard.recentAnalyses')}
          action={
            <Link
              to="/upload"
              className="inline-flex h-8 items-center gap-1.5 rounded-lg bg-brand-600 px-3 text-sm font-medium text-white hover:bg-brand-700"
            >
              <Upload className="size-4" aria-hidden /> {t('nav.upload')}
            </Link>
          }
        />
        {analyses.data.length === 0 ? (
          <p className="p-8 text-center text-sm text-fg-muted">{t('dashboard.empty')}</p>
        ) : (
          <ul className="divide-y divide-border-subtle">
            {analyses.data.slice(0, 5).map((analysis) => (
              <li key={analysis.id}>
                <Link
                  to={`/analyses/${analysis.id}`}
                  className="flex flex-wrap items-center justify-between gap-3 px-4 py-3 hover:bg-surface-muted"
                >
                  <span className="min-w-0">
                    <span className="block truncate font-medium">
                      {filenames.get(analysis.contract_id) ?? t('common.contract')}
                    </span>
                    <span className="text-xs text-fg-muted">
                      {analysis.contract_type
                        ? contractTypeLabel(t, analysis.contract_type)
                        : t('dashboard.typePending')}{' '}
                      · {formatDate(analysis.created_at)}
                    </span>
                  </span>
                  <span className="flex items-center gap-3 text-xs text-fg-muted">
                    {analysis.status === 'completed' && (
                      <span>
                        {t('dashboard.clauseSummary', {
                          clauses: analysis.clause_count,
                          highRisk: analysis.high_risk_count,
                        })}
                      </span>
                    )}
                    <StatusBadge status={analysis.status} />
                  </span>
                </Link>
              </li>
            ))}
          </ul>
        )}
      </Card>
    </div>
  )
}
