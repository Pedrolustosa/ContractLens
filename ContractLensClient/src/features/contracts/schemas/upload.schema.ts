import { z } from 'zod'

import { MAX_UPLOAD_MB } from '@/shared/config/constants'

export const pdfFileSchema = z
  .instanceof(File)
  .refine((file) => file.size > 0, 'O arquivo está vazio.')
  .refine(
    (file) => file.type === 'application/pdf' || file.name.toLowerCase().endsWith('.pdf'),
    'Envie um arquivo PDF.',
  )
  .refine(
    (file) => file.size <= MAX_UPLOAD_MB * 1024 * 1024,
    `O arquivo deve ter no máximo ${MAX_UPLOAD_MB} MB.`,
  )

/** Retorna a mensagem de erro ou `null` se o arquivo é aceitável. */
export function validatePdfFile(file: File): string | null {
  const result = pdfFileSchema.safeParse(file)
  return result.success ? null : (result.error.issues[0]?.message ?? 'Arquivo inválido.')
}
