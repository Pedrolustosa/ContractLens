import type { BadgeTone } from '@/shared/ui/badge'

import type { JobStatus, RiskLevel } from './types'

export const RISK_LABELS: Record<RiskLevel, string> = {
  high: 'Risco alto',
  medium: 'Risco médio',
  low: 'Risco baixo',
}

export const RISK_TONES: Record<RiskLevel, BadgeTone> = {
  high: 'danger',
  medium: 'warning',
  low: 'success',
}

export const STATUS_LABELS: Record<JobStatus, string> = {
  pending: 'Na fila',
  running: 'Analisando',
  completed: 'Concluída',
  failed: 'Falhou',
}

export const STATUS_TONES: Record<JobStatus, BadgeTone> = {
  pending: 'neutral',
  running: 'brand',
  completed: 'success',
  failed: 'danger',
}

export const CONTRACT_TYPE_LABELS: Record<string, string> = {
  rental: 'Aluguel',
  services: 'Prestação de serviços',
  financing: 'Financiamento',
  unknown: 'Não identificado',
}
