import type { BadgeTone } from '@/shared/ui/badge'

import type { JobStatus, RiskLevel } from './types'

export const RISK_LABELS: Record<RiskLevel, string> = {
  high: 'High risk',
  medium: 'Medium risk',
  low: 'Low risk',
}

export const RISK_TONES: Record<RiskLevel, BadgeTone> = {
  high: 'danger',
  medium: 'warning',
  low: 'success',
}

export const STATUS_LABELS: Record<JobStatus, string> = {
  pending: 'Queued',
  running: 'Analyzing',
  completed: 'Completed',
  failed: 'Failed',
}

export const STATUS_TONES: Record<JobStatus, BadgeTone> = {
  pending: 'neutral',
  running: 'brand',
  completed: 'success',
  failed: 'danger',
}

export const CONTRACT_TYPE_LABELS: Record<string, string> = {
  rental: 'Rental',
  services: 'Services',
  financing: 'Financing',
  unknown: 'Unidentified',
}
