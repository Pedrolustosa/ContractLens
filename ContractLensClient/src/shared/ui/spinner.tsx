import { Loader2 } from 'lucide-react'
import { useTranslation } from 'react-i18next'

import { cn } from '@/shared/lib/cn'

interface SpinnerProps {
  label?: string
  className?: string
}

export function Spinner({ label, className }: SpinnerProps) {
  const { t } = useTranslation()
  const text = label ?? t('common.loading')
  return (
    <div
      role="status"
      className={cn('flex items-center justify-center gap-2 text-sm text-fg-muted', className)}
    >
      <Loader2 className="size-5 animate-spin" aria-hidden />
      <span>{text}</span>
    </div>
  )
}
