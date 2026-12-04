import { Calculator } from 'lucide-react'
import { useState } from 'react'
import { useTranslation } from 'react-i18next'
import { Link, useParams } from 'react-router-dom'

import {
  AnalysisProgress,
  ClauseList,
  PdfViewer,
  StatusBadge,
  SummaryPanel,
  toHighlights,
  useAnalysis,
  useClauseFilter,
  type Clause,
} from '@/features/analysis'
import { contractFileUrl, useContract } from '@/features/contracts'
import { getErrorMessage } from '@/shared/lib/errors'
import { Alert } from '@/shared/ui/alert'
import { Card, CardHeader } from '@/shared/ui/card'
import { Spinner } from '@/shared/ui/spinner'

export function AnalysisPage() {
  const { t } = useTranslation()
  const { analysisId } = useParams()
  const analysis = useAnalysis(analysisId)
  const contract = useContract(analysis.data?.contract_id)

  const [selected, setSelected] = useState<{ clauseId: string; page: number } | null>(null)
  const [browsedPage, setBrowsedPage] = useState(1)
  const clauses = analysis.data?.clauses ?? []
  const { filter, setFilter, counts, visible } = useClauseFilter(clauses)

  if (analysis.isPending) return <Spinner label={t('analysis.loading')} />
  if (analysis.isError) {
    return (
      <Alert tone="error" title={t('analysis.loadError')}>
        {getErrorMessage(analysis.error)}
      </Alert>
    )
  }

  const data = analysis.data
  if (data.status !== 'completed') return <AnalysisProgress analysis={data} />

  const handleSelect = (clause: Clause) => {
    const page = clause.evidences[0]?.page ?? browsedPage
    setSelected({ clauseId: clause.id, page })
    setBrowsedPage(page)
  }

  return (
    <div className="mx-auto flex max-w-7xl flex-col gap-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="min-w-0">
          <h2 className="truncate text-xl font-semibold">
            {contract.data?.filename ?? t('common.contract')}
          </h2>
          <p className="mt-1 flex items-center gap-2 text-sm text-fg-muted">
            <StatusBadge status={data.status} />{' '}
            {t('analysis.clausesIdentified', { count: data.clauses.length })}
          </p>
        </div>
        {data.contract_type === 'financing' && (
          <Link
            to={`/analyses/${data.id}/financing`}
            className="inline-flex h-10 items-center gap-2 rounded-lg bg-brand-600 px-4 text-sm font-medium text-white hover:bg-brand-700"
          >
            <Calculator className="size-4" aria-hidden /> {t('analysis.confirmFigures')}
          </Link>
        )}
      </div>

      <div className="grid gap-6 lg:grid-cols-[minmax(0,1fr)_minmax(0,1.1fr)]">
        <div className="flex min-w-0 flex-col gap-6">
          <SummaryPanel analysis={data} />
          <Card>
            <CardHeader
              title={t('analysis.clausesTitle')}
              description={t('analysis.clausesDescription')}
            />
            <div className="p-4">
              <ClauseList
                clauses={visible}
                filter={filter}
                counts={counts}
                selectedId={selected?.clauseId ?? null}
                onFilterChange={setFilter}
                onSelect={handleSelect}
              />
            </div>
          </Card>
        </div>

        <div className="min-w-0 lg:sticky lg:top-0 lg:self-start">
          <Card>
            <CardHeader title={t('analysis.documentTitle')} />
            <div className="p-4">
              <PdfViewer
                fileUrl={contractFileUrl(data.contract_id)}
                page={browsedPage}
                onPageChange={setBrowsedPage}
                highlights={toHighlights(clauses)}
                selectedClauseId={selected?.clauseId ?? null}
              />
            </div>
          </Card>
        </div>
      </div>
    </div>
  )
}
