import { FileUp } from 'lucide-react'
import { useId, useState, type ChangeEvent } from 'react'
import { useTranslation } from 'react-i18next'

import { MAX_UPLOAD_MB } from '@/shared/config/constants'
import { cn } from '@/shared/lib/cn'
import { Alert } from '@/shared/ui/alert'

import { useFileDrop } from '../hooks/use-file-drop'
import { validatePdfFile } from '../schemas/upload.schema'

interface UploadDropzoneProps {
  onFile: (file: File) => void
  disabled?: boolean
  error?: string | null
}

export function UploadDropzone({ onFile, disabled = false, error }: UploadDropzoneProps) {
  const { t } = useTranslation()
  const inputId = useId()
  const [validationError, setValidationError] = useState<string | null>(null)

  const handleFile = (file: File) => {
    const problem = validatePdfFile(file)
    setValidationError(problem)
    if (!problem) onFile(file)
  }

  const { isDragging, dropProps } = useFileDrop(handleFile, disabled)

  const handleChange = (event: ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0]
    if (file) handleFile(file)
    event.target.value = ''
  }

  const message = validationError ?? error

  return (
    <div className="flex flex-col gap-3">
      <div
        {...dropProps}
        className={cn(
          'flex flex-col items-center gap-3 rounded-card border-2 border-dashed p-10 text-center transition-colors duration-150',
          isDragging
            ? 'border-brand bg-brand-50 dark:bg-brand-950/40'
            : 'border-border bg-surface-muted/40',
          disabled && 'opacity-60',
        )}
      >
        <span className="inline-flex size-12 items-center justify-center rounded-xl bg-brand-100 text-brand-700 dark:bg-brand-500/20 dark:text-brand-200">
          <FileUp className="size-6" aria-hidden />
        </span>
        <p className="font-medium">{t('upload.drag')}</p>
        <p className="text-sm text-fg-muted">{t('upload.orChoose', { maxMb: MAX_UPLOAD_MB })}</p>
        <label
          htmlFor={inputId}
          className={cn(
            'inline-flex h-10 min-h-10 cursor-pointer items-center rounded-lg bg-brand px-4 text-sm font-medium text-brand-fg transition-colors duration-150 hover:bg-brand-700 has-[:focus-visible]:outline-2 has-[:focus-visible]:outline-offset-2 has-[:focus-visible]:outline-focus-ring dark:hover:bg-brand-400',
            disabled && 'pointer-events-none opacity-50',
          )}
        >
          {t('upload.chooseFile')}
          <input
            id={inputId}
            type="file"
            accept="application/pdf,.pdf"
            className="sr-only"
            disabled={disabled}
            onChange={handleChange}
          />
        </label>
      </div>
      {message && <Alert tone="error">{message}</Alert>}
    </div>
  )
}
