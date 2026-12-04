import { useTranslation } from 'react-i18next'

import { formatCurrency } from '@/shared/lib/format'
import { Card, CardHeader } from '@/shared/ui/card'

import type { YearSummary } from '../types'

export function YearlyTable({ years }: { years: YearSummary[] }) {
  const { t } = useTranslation()
  return (
    <Card>
      <CardHeader title={t('financing.yearlyTitle')} description={t('financing.yearlyDescription')} />
      <div className="max-h-96 overflow-auto">
        <table className="w-full min-w-[32rem] text-left text-sm">
          <thead className="sticky top-0 border-b border-border-subtle bg-surface-raised text-xs text-fg-muted uppercase">
            <tr>
              <th scope="col" className="px-4 py-3 font-medium">
                {t('financing.year')}
              </th>
              <th scope="col" className="px-4 py-3 font-medium">
                {t('financing.interest')}
              </th>
              <th scope="col" className="px-4 py-3 font-medium">
                {t('financing.amortization')}
              </th>
              <th scope="col" className="px-4 py-3 font-medium">
                {t('financing.totalPaid')}
              </th>
              <th scope="col" className="px-4 py-3 font-medium">
                {t('financing.closingBalance')}
              </th>
            </tr>
          </thead>
          <tbody className="divide-y divide-border-subtle">
            {years.map((year) => (
              <tr key={year.year}>
                <th scope="row" className="px-4 py-2 font-medium">
                  {year.year}
                </th>
                <td className="px-4 py-2">{formatCurrency(year.interest)}</td>
                <td className="px-4 py-2">{formatCurrency(year.amortization)}</td>
                <td className="px-4 py-2">{formatCurrency(year.paid)}</td>
                <td className="px-4 py-2">{formatCurrency(year.closing_balance)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </Card>
  )
}
