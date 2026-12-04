import { z } from 'zod'

export const riskFilterSchema = z.enum(['all', 'high', 'medium', 'low'])
export type RiskFilter = z.infer<typeof riskFilterSchema>

export function parseRiskFilter(value: string | null): RiskFilter {
  const parsed = riskFilterSchema.safeParse(value)
  return parsed.success ? parsed.data : 'all'
}
