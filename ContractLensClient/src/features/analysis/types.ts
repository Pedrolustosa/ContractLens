import type { components } from '@/shared/lib/api/schema'

export type Analysis = components['schemas']['AnalysisOut']
export type AnalysisSummary = components['schemas']['AnalysisSummaryOut']
export type Clause = components['schemas']['ClauseOut']
export type Evidence = components['schemas']['EvidenceOut']
export type Figure = components['schemas']['FigureOut']
export type RiskLevel = Clause['risk']
export type JobStatus = Analysis['status']

/** Trecho a destacar no PDF, em pontos PDF, com o tamanho da página para escalar. */
export interface Highlight {
  id: string
  clauseId: string
  risk: RiskLevel
  page: number
  x0: number
  top: number
  x1: number
  bottom: number
  pageWidth: number
  pageHeight: number
}
