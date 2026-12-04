import { z } from 'zod'

export const contractSortSchema = z.enum([
  'created_at_desc',
  'created_at_asc',
  'filename_asc',
  'filename_desc',
])

export const listContractsParamsSchema = z.object({
  search: z.string().default(''),
  sort: contractSortSchema.default('created_at_desc'),
  page: z.number().int().min(1).default(1),
  page_size: z.number().int().min(1).max(50).default(10),
})

export type ContractsListParams = z.infer<typeof listContractsParamsSchema>
