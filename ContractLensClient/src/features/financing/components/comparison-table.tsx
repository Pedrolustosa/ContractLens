import { formatCurrency, formatPercent } from '@/shared/lib/format'
import { Badge } from '@/shared/ui/badge'
import { Card, CardHeader } from '@/shared/ui/card'

import type { ComparisonItem } from '../types'

const formatValue = (item: ComparisonItem, value: number | null): string => {
  if (value === null) return '—'
  return item.unit === 'percent' ? formatPercent(value) : formatCurrency(value)
}

function Verdict({ item }: { item: ComparisonItem }) {
  if (item.declared === null) return <Badge>No declared value</Badge>
  return item.diverges ? (
    <Badge tone="danger">Diverges</Badge>
  ) : (
    <Badge tone="success">Matches</Badge>
  )
}

export function ComparisonTable({ items }: { items: ComparisonItem[] }) {
  const divergent = items.some((item) => item.diverges)
  return (
    <Card>
      <CardHeader
        title="Declared in contract vs recalculated"
        description={
          divergent
            ? 'There is a divergence between the contract and the calculation: ask the institution for clarification.'
            : 'Compares what the contract declares with the recalculation from the confirmed figures.'
        }
      />
      <div className="overflow-x-auto">
        <table className="w-full min-w-[32rem] text-left text-sm">
          <thead className="border-b border-border-subtle text-xs text-fg-muted uppercase">
            <tr>
              <th scope="col" className="px-4 py-3 font-medium">
                Item
              </th>
              <th scope="col" className="px-4 py-3 font-medium">
                Declared
              </th>
              <th scope="col" className="px-4 py-3 font-medium">
                Recalculated
              </th>
              <th scope="col" className="px-4 py-3 font-medium">
                Difference
              </th>
              <th scope="col" className="px-4 py-3 font-medium">
                Status
              </th>
            </tr>
          </thead>
          <tbody className="divide-y divide-border-subtle">
            {items.map((item) => (
              <tr key={item.key}>
                <th scope="row" className="px-4 py-3 font-medium">
                  {item.label}
                </th>
                <td className="px-4 py-3 tabular-nums">{formatValue(item, item.declared)}</td>
                <td className="px-4 py-3 tabular-nums">{formatValue(item, item.calculated)}</td>
                <td className="px-4 py-3 tabular-nums">{formatValue(item, item.difference)}</td>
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
