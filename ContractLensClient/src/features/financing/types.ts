import type { components } from '@/shared/lib/api/schema'

export type Financing = components['schemas']['FinancingOut']
export type FinancingRequest = components['schemas']['FinancingInputsIn']
export type ComparisonItem = components['schemas']['ComparisonItemOut']
export type ScheduleRow = components['schemas']['ScheduleRowOut']
export type YearSummary = components['schemas']['YearSummaryOut']

export interface SourceFigure {
  key: string
  value: string
  quote: string
  page: number | null
}
