import { useTranslation } from 'react-i18next'
import {
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'

import { formatCurrency } from '@/shared/lib/format'
import { Card, CardHeader } from '@/shared/ui/card'

import type { Financing } from '../types'

const compact = new Intl.NumberFormat('pt-BR', { notation: 'compact', maximumFractionDigits: 1 })

export function AmortizationChart({ financing }: { financing: Financing }) {
  const { t } = useTranslation()
  const data = financing.baseline_schedule.map((row, index) => ({
    month: row.month,
    baseline: row.balance,
    withExtras: financing.schedule[index]?.balance ?? 0,
  }))
  const hasExtras = financing.months_saved > 0 || financing.interest_saved > 0

  return (
    <Card>
      <CardHeader
        title={t('financing.chartTitle')}
        description={hasExtras ? t('financing.chartWithExtras') : t('financing.chartBaseline')}
      />
      <div role="img" aria-label={t('financing.chartAria')} className="h-80 p-4">
        <ResponsiveContainer width="100%" height="100%">
          <LineChart data={data} margin={{ top: 8, right: 16, bottom: 8, left: 8 }}>
            <CartesianGrid stroke="var(--color-border-subtle)" strokeDasharray="3 3" />
            <XAxis dataKey="month" tick={{ fontSize: 12 }} />
            <YAxis
              tickFormatter={(value: number) => compact.format(value)}
              tick={{ fontSize: 12 }}
              width={56}
            />
            <Tooltip
              formatter={(value) => formatCurrency(Number(value))}
              labelFormatter={(label) =>
                t('financing.chartMonth', { month: String(label as number | string) })
              }
              contentStyle={{
                background: 'var(--color-surface-raised)',
                border: '1px solid var(--color-border-subtle)',
                borderRadius: 8,
              }}
            />
            <Legend />
            <Line
              name={t('financing.chartOriginal')}
              dataKey="baseline"
              dot={false}
              stroke="var(--color-fg-muted)"
              strokeWidth={2}
            />
            {hasExtras && (
              <Line
                name={t('financing.chartExtras')}
                dataKey="withExtras"
                dot={false}
                stroke="var(--color-brand-600)"
                strokeWidth={2}
              />
            )}
          </LineChart>
        </ResponsiveContainer>
      </div>
    </Card>
  )
}
