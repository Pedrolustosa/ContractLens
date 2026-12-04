import { z } from 'zod'

import { MAX_UPLOAD_MB } from '@/shared/config/constants'

export const pdfFileSchema = z
  .instanceof(File)
  .refine((file) => file.size > 0, 'The file is empty.')
  .refine(
    (file) => file.type === 'application/pdf' || file.name.toLowerCase().endsWith('.pdf'),
    'Please upload a PDF file.',
  )
  .refine(
    (file) => file.size <= MAX_UPLOAD_MB * 1024 * 1024,
    `The file must be at most ${MAX_UPLOAD_MB} MB.`,
  )

export function validatePdfFile(file: File): string | null {
  const result = pdfFileSchema.safeParse(file)
  return result.success ? null : (result.error.issues[0]?.message ?? 'Invalid file.')
}
