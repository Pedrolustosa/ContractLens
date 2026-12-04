import type { HTMLAttributes } from 'react'

import { cn } from '@/shared/lib/cn'

export type BadgeTone = 'neutral' | 'success' | 'warning' | 'danger' | 'brand'

const tones: Record<BadgeTone, string> = {
  neutral: 'bg-surface-muted text-fg-muted border border-border',
  success: 'bg-success-soft text-success-soft-fg border border-success-soft-border',
  warning: 'bg-warning-soft text-warning-soft-fg border border-warning-soft-border',
  danger: 'bg-danger-soft text-danger-soft-fg border border-danger-soft-border',
  brand: 'bg-brand-100 text-brand-800 border border-brand-200 dark:bg-brand-500/20 dark:text-brand-200 dark:border-brand-700/40',
}

interface BadgeProps extends HTMLAttributes<HTMLSpanElement> {
  tone?: BadgeTone
}

export function Badge({ tone = 'neutral', className, ...props }: BadgeProps) {
  return (
    <span
      className={cn(
        'inline-flex items-center gap-1 rounded-full px-2.5 py-0.5 text-xs font-medium whitespace-nowrap',
        tones[tone],
        className,
      )}
      {...props}
    />
  )
}
