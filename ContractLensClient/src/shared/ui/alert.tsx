import { AlertTriangle, CheckCircle2, Info, XCircle } from 'lucide-react'
import type { ReactNode } from 'react'

import { cn } from '@/shared/lib/cn'

type Tone = 'info' | 'error' | 'success' | 'warning'

const styles: Record<Tone, string> = {
  info: 'border-info-soft-border bg-info-soft text-info-soft-fg',
  error: 'border-danger-soft-border bg-danger-soft text-danger-soft-fg',
  success: 'border-success-soft-border bg-success-soft text-success-soft-fg',
  warning: 'border-warning-soft-border bg-warning-soft text-warning-soft-fg',
}

const icons = {
  info: Info,
  error: XCircle,
  success: CheckCircle2,
  warning: AlertTriangle,
} as const

interface AlertProps {
  tone?: Tone
  title?: string
  children?: ReactNode
  className?: string
}

export function Alert({ tone = 'info', title, children, className }: AlertProps) {
  const Icon = icons[tone]
  return (
    <div
      role={tone === 'error' ? 'alert' : 'status'}
      className={cn('flex gap-3 rounded-xl border p-4 text-sm', styles[tone], className)}
    >
      <Icon className="mt-0.5 size-4 shrink-0" aria-hidden />
      <div className="min-w-0">
        {title && <p className="font-semibold">{title}</p>}
        {children && <div className={cn(title && 'mt-1')}>{children}</div>}
      </div>
    </div>
  )
}
