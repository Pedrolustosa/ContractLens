import { z } from 'zod'

const analysisStatusSchema = z.enum(['pending', 'running', 'completed', 'failed'])

export const listAnalysesParamsSchema = z.object({
  contract_ids: z.array(z.string().uuid()).max(50).optional(),
  status: analysisStatusSchema.optional(),
  has_high_risk: z.boolean().optional(),
  page: z.number().int().min(1).default(1),
  page_size: z.number().int().min(1).max(50).default(10),
})

export type ListAnalysesParams = z.infer<typeof listAnalysesParamsSchema>
