import { Badge } from '@/shared/ui/badge'

import { STATUS_LABELS, STATUS_TONES } from '../labels'
import type { JobStatus } from '../types'

export function StatusBadge({ status }: { status: JobStatus }) {
  return <Badge tone={STATUS_TONES[status]}>{STATUS_LABELS[status]}</Badge>
}
