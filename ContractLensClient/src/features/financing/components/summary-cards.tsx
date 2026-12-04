import { formatCurrency, formatPercent } from '@/shared/lib/format'
import { Card } from '@/shared/ui/card'

import type { Financing } from '../types'

function Metric({ label, value, hint }: { label: string; value: string; hint?: string }) {
  return (
    <Card className="p-4">
      <p className="text-xs text-fg-muted">{label}</p>
      <p className="mt-1 text-xl font-semibold">{value}</p>
      {hint && <p className="mt-1 text-xs text-fg-muted">{hint}</p>}
    </Card>
  )
}

export function SummaryCards({ financing }: { financing: Financing }) {
  const { with_extras: scenario, baseline } = financing
  const hasExtras = financing.months_saved > 0 || financing.interest_saved > 0
  return (
    <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
      <Metric
        label="First installment (recalculated)"
        value={formatCurrency(financing.first_payment)}
        hint={`Monthly rate of ${formatPercent(financing.monthly_rate_percent)}`}
      />
      <Metric label="Annual CET (recalculated)" value={formatPercent(financing.cet_annual_percent)} />
      <Metric
        label="Total cost"
        value={formatCurrency(scenario.total_cost)}
        hint={hasExtras ? `Without extras: ${formatCurrency(baseline.total_cost)}` : undefined}
      />
      <Metric label="Total interest" value={formatCurrency(scenario.total_interest)} />
      {hasExtras && (
        <Card className="border-emerald-300 bg-emerald-50 p-4 sm:col-span-2 xl:col-span-4 dark:border-emerald-900 dark:bg-emerald-950/40">
          <p className="text-sm font-medium">
            Effect of extra amortizations: savings of {formatCurrency(financing.interest_saved)} in
            interest and {financing.months_saved}{' '}
            {financing.months_saved === 1 ? 'month' : 'months'} fewer.
          </p>
        </Card>
      )}
    </div>
  )
}
