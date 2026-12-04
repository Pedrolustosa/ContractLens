import ReactMarkdown from 'react-markdown'
import { useTranslation } from 'react-i18next'

import { Card, CardHeader } from '@/shared/ui/card'

import { contractTypeLabel } from '../labels'
import type { Analysis } from '../types'

export function SummaryPanel({ analysis }: { analysis: Analysis }) {
  const { t } = useTranslation()
  const typeLabel = analysis.contract_type
    ? contractTypeLabel(t, analysis.contract_type)
    : null
  return (
    <Card>
      <CardHeader
        title={t('analysis.summaryTitle')}
        description={typeLabel ? t('analysis.identifiedType', { type: typeLabel }) : undefined}
      />
      <div className="space-y-2 p-4 text-sm [&_li]:ml-5 [&_li]:list-disc [&_strong]:font-semibold">
        <ReactMarkdown>{analysis.summary ?? ''}</ReactMarkdown>
      </div>
    </Card>
  )
}
