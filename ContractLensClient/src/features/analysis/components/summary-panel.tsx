import ReactMarkdown from 'react-markdown'

import { Card, CardHeader } from '@/shared/ui/card'

import { CONTRACT_TYPE_LABELS } from '../labels'
import type { Analysis } from '../types'

export function SummaryPanel({ analysis }: { analysis: Analysis }) {
  const typeLabel = analysis.contract_type
    ? (analysis.contract_type_label ?? CONTRACT_TYPE_LABELS[analysis.contract_type])
    : null
  return (
    <Card>
      <CardHeader
        title="Resumo em linguagem simples"
        description={typeLabel ? `Tipo identificado: ${typeLabel}` : undefined}
      />
      <div className="space-y-2 p-4 text-sm [&_li]:ml-5 [&_li]:list-disc [&_strong]:font-semibold">
        <ReactMarkdown>{analysis.summary ?? ''}</ReactMarkdown>
      </div>
    </Card>
  )
}
