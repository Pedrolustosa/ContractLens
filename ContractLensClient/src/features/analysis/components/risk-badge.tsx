import { useTranslation } from 'react-i18next'

import { Badge } from '@/shared/ui/badge'

import { riskLabel, RISK_TONES } from '../labels'
import type { RiskLevel } from '../types'

export function RiskBadge({ risk }: { risk: RiskLevel }) {
  const { t } = useTranslation()
  return <Badge tone={RISK_TONES[risk]}>{riskLabel(t, risk)}</Badge>
}
