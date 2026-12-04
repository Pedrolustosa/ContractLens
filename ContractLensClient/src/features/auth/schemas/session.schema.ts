import { z } from 'zod'

export const sessionUserSchema = z.object({
  id: z.string().min(1),
  email: z.string().email(),
})

export const persistedSessionSchema = z.object({
  user: sessionUserSchema.nullable(),
  token: z.string().nullable(),
  expiresAt: z.number().nullable(),
})
