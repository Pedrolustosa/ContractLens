import { z } from 'zod'

import { MAX_UPLOAD_MB } from '@/shared/config/constants'
import i18n from '@/shared/i18n'

export function createPdfFileSchema() {
  return z
    .instanceof(File)
    .refine((file) => file.size > 0, i18n.t('upload.emptyFile'))
    .refine(
      (file) => file.type === 'application/pdf' || file.name.toLowerCase().endsWith('.pdf'),
      i18n.t('upload.notPdf'),
    )
    .refine(
      (file) => file.size <= MAX_UPLOAD_MB * 1024 * 1024,
      i18n.t('upload.tooLarge', { maxMb: MAX_UPLOAD_MB }),
    )
}

export const pdfFileSchema = createPdfFileSchema()

export function validatePdfFile(file: File): string | null {
  const result = createPdfFileSchema().safeParse(file)
  return result.success ? null : (result.error.issues[0]?.message ?? i18n.t('upload.invalidFile'))
}
