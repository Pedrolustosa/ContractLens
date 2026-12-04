import { Badge } from '@/shared/ui/badge'

import { RISK_LABELS, RISK_TONES } from '../labels'
import type { RiskLevel } from '../types'

export function RiskBadge({ risk }: { risk: RiskLevel }) {
  return <Badge tone={RISK_TONES[risk]}>{RISK_LABELS[risk]}</Badge>
}
