import { useId, type InputHTMLAttributes, type ReactNode, type SelectHTMLAttributes } from 'react'

import { cn } from '@/shared/lib/cn'

const control =
  'h-10 w-full rounded-lg border border-border-subtle bg-surface-raised px-3 text-sm text-fg placeholder:text-fg-muted focus-visible:outline-2 focus-visible:outline-brand-500 disabled:opacity-60 aria-[invalid=true]:border-risk-high'

interface FieldProps {
  label: string
  hint?: ReactNode
  error?: string
}

type InputProps = InputHTMLAttributes<HTMLInputElement> & FieldProps

export function Input({ label, hint, error, className, id, ...props }: InputProps) {
  const generated = useId()
  const inputId = id ?? generated
  const messageId = `${inputId}-message`
  return (
    <div className="flex flex-col gap-1.5">
      <label htmlFor={inputId} className="text-sm font-medium">
        {label}
      </label>
      <input
        id={inputId}
        aria-invalid={error ? true : undefined}
        aria-describedby={error || hint ? messageId : undefined}
        className={cn(control, className)}
        {...props}
      />
      {(error || hint) && (
        <p id={messageId} className={cn('text-xs', error ? 'text-risk-high' : 'text-fg-muted')}>
          {error ?? hint}
        </p>
      )}
    </div>
  )
}

type SelectProps = SelectHTMLAttributes<HTMLSelectElement> & FieldProps

export function Select({ label, hint, error, className, id, children, ...props }: SelectProps) {
  const generated = useId()
  const selectId = id ?? generated
  const messageId = `${selectId}-message`
  return (
    <div className="flex flex-col gap-1.5">
      <label htmlFor={selectId} className="text-sm font-medium">
        {label}
      </label>
      <select
        id={selectId}
        aria-invalid={error ? true : undefined}
        aria-describedby={error || hint ? messageId : undefined}
        className={cn(control, className)}
        {...props}
      >
        {children}
      </select>
      {(error || hint) && (
        <p id={messageId} className={cn('text-xs', error ? 'text-risk-high' : 'text-fg-muted')}>
          {error ?? hint}
        </p>
      )}
    </div>
  )
}
