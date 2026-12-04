import { cn } from '@/shared/lib/cn'

export type ButtonVariant = 'primary' | 'secondary' | 'outline' | 'ghost' | 'danger'
export type ButtonSize = 'sm' | 'md' | 'lg' | 'icon'

export const buttonVariants: Record<ButtonVariant, string> = {
  primary: 'bg-brand text-brand-fg hover:bg-brand-700 dark:hover:bg-brand-400',
  secondary:
    'border border-border bg-surface-raised text-fg hover:bg-surface-muted disabled:opacity-50',
  outline:
    'border border-border-strong bg-transparent text-fg hover:bg-surface-muted disabled:opacity-50',
  ghost: 'text-fg hover:bg-surface-muted disabled:opacity-50',
  danger: 'bg-danger-600 text-white hover:bg-danger-700 disabled:opacity-50',
}

export const buttonSizes: Record<ButtonSize, string> = {
  sm: 'h-8 min-h-8 gap-1.5 px-3 text-sm',
  md: 'h-10 min-h-10 gap-2 px-4 text-sm',
  lg: 'h-11 min-h-11 gap-2 px-5 text-base',
  icon: 'size-10 min-h-10 min-w-10',
}

export const buttonBaseClassName =
  'inline-flex items-center justify-center rounded-lg font-medium transition-colors duration-150 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-focus-ring'

export function linkButtonClassName(
  variant: ButtonVariant = 'primary',
  size: ButtonSize = 'md',
  className?: string,
): string {
  return cn(buttonBaseClassName, buttonVariants[variant], buttonSizes[size], className)
}
