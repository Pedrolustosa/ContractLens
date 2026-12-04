import { z } from 'zod'

export const riskFilterSchema = z.enum(['all', 'high', 'medium', 'low'])
export type RiskFilter = z.infer<typeof riskFilterSchema>

/** Valida o parâmetro de URL `?risco=`; qualquer valor inválido vira `all`. */
export function parseRiskFilter(value: string | null): RiskFilter {
  const parsed = riskFilterSchema.safeParse(value)
  return parsed.success ? parsed.data : 'all'
}
