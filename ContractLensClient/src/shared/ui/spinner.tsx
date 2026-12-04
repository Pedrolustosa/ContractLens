import { Loader2 } from 'lucide-react'

import { cn } from '@/shared/lib/cn'

interface SpinnerProps {
  label?: string
  className?: string
}

export function Spinner({ label = 'Carregando…', className }: SpinnerProps) {
  return (
    <div role="status" className={cn('flex items-center gap-2 text-sm text-fg-muted', className)}>
      <Loader2 className="size-4 animate-spin" aria-hidden />
      <span>{label}</span>
    </div>
  )
}
