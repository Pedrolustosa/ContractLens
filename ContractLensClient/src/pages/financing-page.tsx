import { ArrowLeft } from 'lucide-react'
import { useTranslation } from 'react-i18next'
import { Link, useParams } from 'react-router-dom'

import { useAnalysis } from '@/features/analysis'
import {
  AmortizationChart,
  ComparisonTable,
  FiguresConfirmationForm,
  SummaryCards,
  YearlyTable,
  useCalculateFinancing,
  useConfirmationDefaults,
  useFinancing,
  type SourceFigure,
} from '@/features/financing'
import { getErrorMessage } from '@/shared/lib/errors'
import { Alert } from '@/shared/ui/alert'
import { Skeleton } from '@/shared/ui/skeleton'

export function FinancingPage() {
  const { t } = useTranslation()
  const { analysisId = '' } = useParams()
  const analysis = useAnalysis(analysisId)
  const financing = useFinancing(analysisId)
  const calculate = useCalculateFinancing(analysisId)

  const figures: SourceFigure[] = (analysis.data?.figures ?? []).map((figure) => ({
    key: figure.key,
    value: figure.value,
    quote: figure.quote,
    page: figure.evidences[0]?.page ?? null,
  }))
  const defaults = useConfirmationDefaults(figures, financing.data?.inputs)

  if (analysis.isPending || financing.isPending) {
    return (
      <div className="mx-auto flex max-w-5xl flex-col gap-4">
        <Skeleton className="h-8 w-40" />
        <Skeleton className="h-96" />
      </div>
    )
  }
  if (analysis.isError || financing.isError) {
    return (
      <Alert tone="error" title={t('financing.loadError')}>
        {getErrorMessage(analysis.error ?? financing.error)}
      </Alert>
    )
  }
  if (analysis.data.contract_type !== 'financing') {
    return <Alert tone="warning">{t('financing.notFinancing')}</Alert>
  }

  const result = calculate.data ?? financing.data

  return (
    <div className="mx-auto flex max-w-5xl flex-col gap-6">
      <Link
        to={`/analyses/${analysisId}`}
        className="inline-flex items-center gap-1.5 text-sm font-medium text-brand hover:underline"
      >
        <ArrowLeft className="size-4" aria-hidden /> {t('financing.back')}
      </Link>

      <FiguresConfirmationForm
        key={financing.dataUpdatedAt}
        figures={figures}
        defaultValues={defaults}
        isSubmitting={calculate.isPending}
        onSubmit={(request) => calculate.mutate(request)}
      />
      {calculate.isError && (
        <Alert tone="error" title={t('financing.calcError')}>
          {getErrorMessage(calculate.error)}
        </Alert>
      )}

      {result && (
        <section aria-label={t('financing.result')} className="flex flex-col gap-6">
          <SummaryCards financing={result} />
          <ComparisonTable items={result.comparisons} />
          <AmortizationChart financing={result} />
          <YearlyTable years={result.yearly} />
        </section>
      )}
    </div>
  )
}
