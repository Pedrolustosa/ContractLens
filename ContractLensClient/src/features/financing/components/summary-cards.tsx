import { useTranslation } from 'react-i18next'

import { formatCurrency, formatPercent } from '@/shared/lib/format'
import { Card } from '@/shared/ui/card'

import type { Financing } from '../types'

function Metric({ label, value, hint }: { label: string; value: string; hint?: string }) {
  return (
    <Card variant="kpi" className="p-4">
      <p className="text-xs text-fg-muted">{label}</p>
      <p className="mt-1 text-xl font-semibold tabular-nums tracking-tight">{value}</p>
      {hint && <p className="mt-1 text-xs text-fg-muted">{hint}</p>}
    </Card>
  )
}

export function SummaryCards({ financing }: { financing: Financing }) {
  const { t } = useTranslation()
  const { with_extras: scenario, baseline } = financing
  const hasExtras = financing.months_saved > 0 || financing.interest_saved > 0
  return (
    <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
      <Metric
        label={t('financing.firstInstallment')}
        value={formatCurrency(financing.first_payment)}
        hint={t('financing.monthlyRateHint', {
          rate: formatPercent(financing.monthly_rate_percent),
        })}
      />
      <Metric
        label={t('financing.annualCet')}
        value={formatPercent(financing.cet_annual_percent)}
      />
      <Metric
        label={t('financing.totalCost')}
        value={formatCurrency(scenario.total_cost)}
        hint={
          hasExtras
            ? t('financing.withoutExtras', { value: formatCurrency(baseline.total_cost) })
            : undefined
        }
      />
      <Metric label={t('financing.totalInterest')} value={formatCurrency(scenario.total_interest)} />
      {hasExtras && (
        <Card
          variant="emphasis"
          className="border-success-soft-border bg-success-soft p-4 text-success-soft-fg sm:col-span-2 xl:col-span-4"
        >
          <p className="text-sm font-medium">
            {t('financing.extrasEffect', {
              interest: formatCurrency(financing.interest_saved),
              months: financing.months_saved,
              monthLabel:
                financing.months_saved === 1 ? t('financing.month') : t('financing.months'),
            })}
          </p>
        </Card>
      )}
    </div>
  )
}
