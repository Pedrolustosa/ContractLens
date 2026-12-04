import { FileUp } from 'lucide-react'
import { useId, useState, type ChangeEvent } from 'react'

import { MAX_UPLOAD_MB } from '@/shared/config/constants'
import { cn } from '@/shared/lib/cn'
import { Alert } from '@/shared/ui/alert'

import { useFileDrop } from '../hooks/use-file-drop'
import { validatePdfFile } from '../schemas/upload.schema'

interface UploadDropzoneProps {
  onFile: (file: File) => void
  disabled?: boolean
  /** Erro vindo do envio (ex.: PDF escaneado), exibido junto da área. */
  error?: string | null
}

export function UploadDropzone({ onFile, disabled = false, error }: UploadDropzoneProps) {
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
          'flex flex-col items-center gap-3 rounded-card border-2 border-dashed p-10 text-center transition-colors',
          isDragging ? 'border-brand-500 bg-brand-50 dark:bg-brand-950' : 'border-border-subtle',
          disabled && 'opacity-60',
        )}
      >
        <FileUp className="size-10 text-brand-600" aria-hidden />
        <p className="font-medium">Arraste o contrato em PDF para cá</p>
        <p className="text-sm text-fg-muted">
          ou escolha um arquivo (somente PDF com texto selecionável, até {MAX_UPLOAD_MB} MB)
        </p>
        <label
          htmlFor={inputId}
          className={cn(
            'inline-flex h-10 cursor-pointer items-center rounded-lg bg-brand-600 px-4 text-sm font-medium text-white hover:bg-brand-700 has-[:focus-visible]:outline-2 has-[:focus-visible]:outline-offset-2 has-[:focus-visible]:outline-brand-500',
            disabled && 'pointer-events-none opacity-50',
          )}
        >
          Escolher arquivo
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
