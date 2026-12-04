import { z } from 'zod'

export const sessionUserSchema = z.object({
  name: z.string().min(1),
  email: z.string().min(1),
  permissions: z.array(z.string()),
})

export const persistedSessionSchema = z.object({
  user: sessionUserSchema.nullable(),
  token: z.string().nullable(),
})
