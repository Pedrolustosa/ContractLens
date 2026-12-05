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
import { useContract, useContractFile } from '@/features/contracts'
import { DownloadReportButton } from '@/features/reports'
import { getErrorMessage } from '@/shared/lib/errors'
import { Alert } from '@/shared/ui/alert'
import { linkButtonClassName } from '@/shared/ui/button-styles'
import { Card, CardBody, CardHeader } from '@/shared/ui/card'
import { Spinner } from '@/shared/ui/spinner'

export function AnalysisPage() {
  const { t } = useTranslation()
  const { analysisId } = useParams()
  const analysis = useAnalysis(analysisId)
  const contract = useContract(analysis.data?.contract_id)
  const pdf = useContractFile(analysis.data?.contract_id)

  const [selected, setSelected] = useState<{ analysisId: string; clauseId: string; page: number } | null>(
    null,
  )
  const [browsedPageState, setBrowsedPageState] = useState<{ analysisId: string; page: number } | null>(
    null,
  )
  const clauses = analysis.data?.clauses ?? []
  const { filter, setFilter, counts, visible } = useClauseFilter(clauses)
  const currentAnalysisId = analysisId ?? ''
  const selectedClauseId = selected?.analysisId === currentAnalysisId ? selected.clauseId : null
  const browsedPage = browsedPageState?.analysisId === currentAnalysisId ? browsedPageState.page : 1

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
    setSelected({ analysisId: currentAnalysisId, clauseId: clause.id, page })
    setBrowsedPageState({ analysisId: currentAnalysisId, page })
  }

  return (
    <div className="mx-auto flex max-w-7xl flex-col gap-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="min-w-0">
          <h2 className="truncate text-xl font-semibold tracking-tight">
            {contract.data?.filename ?? t('common.contract')}
          </h2>
          <p className="mt-1 flex items-center gap-2 text-sm text-fg-muted">
            <StatusBadge status={data.status} />{' '}
            <span className="tabular-nums">
              {t('analysis.clausesIdentified', { count: data.clauses.length })}
            </span>
          </p>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <DownloadReportButton analysisId={data.id} />
          {data.contract_type === 'financing' && (
            <Link
              to={`/analyses/${data.id}/financing`}
              className={linkButtonClassName('primary', 'md')}
            >
              <Calculator className="size-4" aria-hidden /> {t('analysis.confirmFigures')}
            </Link>
          )}
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-12">
        <div className="flex min-w-0 flex-col gap-6 lg:col-span-5">
          <SummaryPanel analysis={data} />
          <Card>
            <CardHeader
              title={t('analysis.clausesTitle')}
              description={t('analysis.clausesDescription')}
            />
            <CardBody>
              <ClauseList
                clauses={visible}
                filter={filter}
                counts={counts}
                selectedId={selectedClauseId}
                onFilterChange={setFilter}
                onSelect={handleSelect}
              />
            </CardBody>
          </Card>
        </div>

        <div className="min-w-0 lg:sticky lg:top-0 lg:col-span-7 lg:self-start">
          <Card>
            <CardHeader title={t('analysis.documentTitle')} />
            <CardBody>
              {pdf.isLoading && <Spinner label={t('analysis.loadingPdf')} className="p-6" />}
              {pdf.error && <Alert tone="error">{pdf.error}</Alert>}
              {pdf.fileUrl && (
                <PdfViewer
                  key={data.contract_id}
                  fileUrl={pdf.fileUrl}
                  page={browsedPage}
                  onPageChange={(page) => setBrowsedPageState({ analysisId: currentAnalysisId, page })}
                  highlights={toHighlights(clauses)}
                  selectedClauseId={selectedClauseId}
                />
              )}
            </CardBody>
          </Card>
        </div>
      </div>
    </div>
  )
}
