import type { TFunction } from 'i18next'

import type { BadgeTone } from '@/shared/ui/badge'

import type { JobStatus, RiskLevel } from './types'

export const RISK_TONES: Record<RiskLevel, BadgeTone> = {
  high: 'danger',
  medium: 'warning',
  low: 'success',
}

export const STATUS_TONES: Record<JobStatus, BadgeTone> = {
  pending: 'neutral',
  running: 'brand',
  completed: 'success',
  failed: 'danger',
}

export function riskLabel(t: TFunction, risk: RiskLevel): string {
  return t(`labels.risk.${risk}`)
}

export function statusLabel(t: TFunction, status: JobStatus): string {
  return t(`labels.status.${status}`)
}

export function contractTypeLabel(t: TFunction, type: string): string {
  const key = `labels.contractType.${type}`
  const translated = t(key)
  return translated === key ? type : translated
}
