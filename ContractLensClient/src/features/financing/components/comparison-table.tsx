import { useTranslation } from 'react-i18next'

import { formatCurrency, formatPercent } from '@/shared/lib/format'
import { Badge } from '@/shared/ui/badge'
import { Card, CardHeader } from '@/shared/ui/card'

import type { ComparisonItem } from '../types'

const formatValue = (item: ComparisonItem, value: number | null): string => {
  if (value === null) return '—'
  return item.unit === 'percent' ? formatPercent(value) : formatCurrency(value)
}

function itemLabel(t: (key: string) => string, item: ComparisonItem): string {
  if (item.key === 'installment') return t('financing.compareInstallment')
  if (item.key === 'cet') return t('financing.compareCet')
  return item.label
}

function Verdict({ item }: { item: ComparisonItem }) {
  const { t } = useTranslation()
  if (item.declared === null) return <Badge>{t('financing.noDeclared')}</Badge>
  return item.diverges ? (
    <Badge tone="danger">{t('financing.diverges')}</Badge>
  ) : (
    <Badge tone="success">{t('financing.matches')}</Badge>
  )
}

export function ComparisonTable({ items }: { items: ComparisonItem[] }) {
  const { t } = useTranslation()
  const divergent = items.some((item) => item.diverges)
  return (
    <Card>
      <CardHeader
        title={t('financing.comparisonTitle')}
        description={
          divergent ? t('financing.comparisonDiverges') : t('financing.comparisonOk')
        }
      />
      <div className="overflow-x-auto">
        <table className="w-full min-w-128 text-left text-sm">
          <thead className="border-b border-border text-xs tracking-wide text-fg-muted uppercase">
            <tr>
              <th scope="col" className="px-4 py-3 font-medium">
                {t('financing.item')}
              </th>
              <th scope="col" className="px-4 py-3 font-medium">
                {t('financing.declared')}
              </th>
              <th scope="col" className="px-4 py-3 font-medium">
                {t('financing.recalculated')}
              </th>
              <th scope="col" className="px-4 py-3 font-medium">
                {t('financing.difference')}
              </th>
              <th scope="col" className="px-4 py-3 font-medium">
                {t('financing.status')}
              </th>
            </tr>
          </thead>
          <tbody className="divide-y divide-border">
            {items.map((item) => (
              <tr key={item.key}>
                <th scope="row" className="px-4 py-3 font-medium">
                  {itemLabel(t, item)}
                </th>
                <td className="px-4 py-3 text-right tabular-nums">
                  {formatValue(item, item.declared)}
                </td>
                <td className="px-4 py-3 text-right tabular-nums">
                  {formatValue(item, item.calculated)}
                </td>
                <td className="px-4 py-3 text-right tabular-nums">
                  {formatValue(item, item.difference)}
                </td>
                <td className="px-4 py-3">
                  <Verdict item={item} />
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </Card>
  )
}
