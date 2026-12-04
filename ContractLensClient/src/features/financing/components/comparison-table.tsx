import { formatCurrency, formatPercent } from '@/shared/lib/format'
import { Badge } from '@/shared/ui/badge'
import { Card, CardHeader } from '@/shared/ui/card'

import type { ComparisonItem } from '../types'

const formatValue = (item: ComparisonItem, value: number | null): string => {
  if (value === null) return '—'
  return item.unit === 'percent' ? formatPercent(value) : formatCurrency(value)
}

function Verdict({ item }: { item: ComparisonItem }) {
  if (item.declared === null) return <Badge>Sem valor declarado</Badge>
  return item.diverges ? (
    <Badge tone="danger">Divergente</Badge>
  ) : (
    <Badge tone="success">Confere</Badge>
  )
}

export function ComparisonTable({ items }: { items: ComparisonItem[] }) {
  const divergent = items.some((item) => item.diverges)
  return (
    <Card>
      <CardHeader
        title="Declarado no contrato x recalculado"
        description={
          divergent
            ? 'Há divergência entre o contrato e o cálculo: vale pedir esclarecimento à instituição.'
            : 'Compara o que o contrato declara com o recálculo a partir dos números confirmados.'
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
                Declarado
              </th>
              <th scope="col" className="px-4 py-3 font-medium">
                Recalculado
              </th>
              <th scope="col" className="px-4 py-3 font-medium">
                Diferença
              </th>
              <th scope="col" className="px-4 py-3 font-medium">
                Situação
              </th>
            </tr>
          </thead>
          <tbody className="divide-y divide-border-subtle">
            {items.map((item) => (
              <tr key={item.key}>
                <th scope="row" className="px-4 py-3 font-medium">
                  {item.label}
                </th>
                <td className="px-4 py-3">{formatValue(item, item.declared)}</td>
                <td className="px-4 py-3">{formatValue(item, item.calculated)}</td>
                <td className="px-4 py-3">{formatValue(item, item.difference)}</td>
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
