import { useTranslation } from 'react-i18next'

import { Badge } from '@/shared/ui/badge'

import { statusLabel, STATUS_TONES } from '../labels'
import type { JobStatus } from '../types'

export function StatusBadge({ status }: { status: JobStatus }) {
  const { t } = useTranslation()
  return <Badge tone={STATUS_TONES[status]}>{statusLabel(t, status)}</Badge>
}
