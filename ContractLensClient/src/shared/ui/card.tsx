import type { HTMLAttributes, ReactNode } from 'react'

import { cn } from '@/shared/lib/cn'

type CardVariant = 'default' | 'interactive' | 'emphasis' | 'kpi'

const variants: Record<CardVariant, string> = {
  default: 'border-border bg-surface-raised shadow-xs',
  interactive:
    'border-border bg-surface-raised shadow-xs transition-colors duration-150 hover:border-border-strong hover:bg-surface-muted focus-within:border-brand-400',
  emphasis: 'border-brand-200 bg-surface-raised shadow-sm dark:border-brand-800',
  kpi: 'border-border bg-surface-raised shadow-xs',
}

interface CardProps extends HTMLAttributes<HTMLDivElement> {
  variant?: CardVariant
}

export function Card({ className, variant = 'default', ...props }: CardProps) {
  return (
    <div
      className={cn('rounded-card border', variants[variant], className)}
      {...props}
    />
  )
}

interface CardHeaderProps {
  title: string
  description?: string
  action?: ReactNode
  className?: string
}

export function CardHeader({ title, description, action, className }: CardHeaderProps) {
  return (
    <div
      className={cn(
        'flex items-start justify-between gap-4 border-b border-border px-4 py-4 lg:px-6',
        className,
      )}
    >
      <div className="min-w-0">
        <h2 className="text-base font-semibold tracking-tight text-fg">{title}</h2>
        {description && <p className="mt-1 text-sm text-fg-muted">{description}</p>}
      </div>
      {action}
    </div>
  )
}

export function CardBody({ className, ...props }: HTMLAttributes<HTMLDivElement>) {
  return <div className={cn('p-4 lg:p-6', className)} {...props} />
}

export function CardFooter({ className, ...props }: HTMLAttributes<HTMLDivElement>) {
  return (
    <div
      className={cn('flex items-center gap-3 border-t border-border px-4 py-4 lg:px-6', className)}
      {...props}
    />
  )
}
