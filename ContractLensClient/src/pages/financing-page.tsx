import { ArrowLeft } from 'lucide-react'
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
import { Spinner } from '@/shared/ui/spinner'

export function FinancingPage() {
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

  if (analysis.isPending || financing.isPending) return <Spinner />
  if (analysis.isError || financing.isError) {
    return (
      <Alert tone="error" title="Não foi possível carregar o financiamento">
        {getErrorMessage(analysis.error ?? financing.error)}
      </Alert>
    )
  }
  if (analysis.data.contract_type !== 'financing') {
    return <Alert tone="warning">Esta análise não é de um contrato de financiamento.</Alert>
  }

  const result = calculate.data ?? financing.data

  return (
    <div className="mx-auto flex max-w-5xl flex-col gap-6">
      <Link
        to={`/analises/${analysisId}`}
        className="inline-flex items-center gap-1.5 text-sm font-medium text-brand-600 hover:underline"
      >
        <ArrowLeft className="size-4" aria-hidden /> Voltar para a análise
      </Link>

      <FiguresConfirmationForm
        key={financing.dataUpdatedAt}
        figures={figures}
        defaultValues={defaults}
        isSubmitting={calculate.isPending}
        onSubmit={(request) => calculate.mutate(request)}
      />
      {calculate.isError && (
        <Alert tone="error" title="Não foi possível calcular">
          {getErrorMessage(calculate.error)}
        </Alert>
      )}

      {result && (
        <section aria-label="Resultado do cálculo" className="flex flex-col gap-6">
          <SummaryCards financing={result} />
          <ComparisonTable items={result.comparisons} />
          <AmortizationChart financing={result} />
          <YearlyTable years={result.yearly} />
        </section>
      )}
    </div>
  )
}
