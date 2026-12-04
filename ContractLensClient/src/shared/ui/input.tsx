import {
  useId,
  type InputHTMLAttributes,
  type ReactNode,
  type SelectHTMLAttributes,
  type TextareaHTMLAttributes,
} from 'react'

import { cn } from '@/shared/lib/cn'

const controlBase =
  'w-full rounded-lg border bg-surface-raised text-sm text-fg placeholder:text-fg-subtle transition-colors duration-150 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-focus-ring disabled:cursor-not-allowed disabled:opacity-60'

const controlState =
  'border-border hover:border-border-strong aria-[invalid=true]:border-danger-600 aria-[invalid=true]:focus-visible:outline-danger-500'

interface FieldProps {
  label: string
  hint?: ReactNode
  error?: string
  success?: string
  prefix?: ReactNode
  suffix?: ReactNode
}

function FieldShell({
  label,
  hint,
  error,
  success,
  inputId,
  messageId,
  children,
}: FieldProps & { inputId: string; messageId: string; children: ReactNode }) {
  const message = error ?? success ?? hint
  return (
    <div className="flex flex-col gap-1.5">
      <label htmlFor={inputId} className="text-sm font-medium text-fg">
        {label}
      </label>
      {children}
      {message && (
        <p
          id={messageId}
          className={cn(
            'text-xs',
            error ? 'text-danger-600 dark:text-danger-soft-fg' : null,
            !error && success ? 'text-success-700 dark:text-success-soft-fg' : null,
            !error && !success ? 'text-fg-muted' : null,
          )}
        >
          {message}
        </p>
      )}
    </div>
  )
}

function AffixControl({
  prefix,
  suffix,
  children,
  invalid,
}: {
  prefix?: ReactNode
  suffix?: ReactNode
  children: ReactNode
  invalid?: boolean
}) {
  if (!prefix && !suffix) return children
  return (
    <div
      aria-invalid={invalid || undefined}
      className={cn(
        'flex h-10 items-center overflow-hidden rounded-lg border bg-surface-raised transition-colors duration-150 focus-within:outline-2 focus-within:outline-offset-2 focus-within:outline-focus-ring',
        controlState,
      )}
    >
      {prefix && (
        <span className="shrink-0 border-r border-border px-3 text-sm text-fg-muted">{prefix}</span>
      )}
      {children}
      {suffix && (
        <span className="shrink-0 border-l border-border px-3 text-sm text-fg-muted">{suffix}</span>
      )}
    </div>
  )
}

type InputProps = InputHTMLAttributes<HTMLInputElement> & FieldProps

export function Input({
  label,
  hint,
  error,
  success,
  prefix,
  suffix,
  className,
  id,
  ...props
}: InputProps) {
  const generated = useId()
  const inputId = id ?? generated
  const messageId = `${inputId}-message`
  const invalid = Boolean(error)
  const input = (
    <input
      id={inputId}
      aria-invalid={invalid || undefined}
      aria-describedby={error || success || hint ? messageId : undefined}
      className={cn(
        controlBase,
        !prefix && !suffix && cn('h-10 px-3', controlState),
        (prefix || suffix) && 'h-10 border-0 bg-transparent px-3 focus-visible:outline-none',
        className,
      )}
      {...props}
    />
  )
  return (
    <FieldShell
      label={label}
      hint={hint}
      error={error}
      success={success}
      inputId={inputId}
      messageId={messageId}
    >
      <AffixControl prefix={prefix} suffix={suffix} invalid={invalid}>
        {input}
      </AffixControl>
    </FieldShell>
  )
}

type SelectProps = SelectHTMLAttributes<HTMLSelectElement> & FieldProps

export function Select({
  label,
  hint,
  error,
  success,
  className,
  id,
  children,
  ...props
}: SelectProps) {
  const generated = useId()
  const selectId = id ?? generated
  const messageId = `${selectId}-message`
  return (
    <FieldShell
      label={label}
      hint={hint}
      error={error}
      success={success}
      inputId={selectId}
      messageId={messageId}
    >
      <select
        id={selectId}
        aria-invalid={error ? true : undefined}
        aria-describedby={error || success || hint ? messageId : undefined}
        className={cn(controlBase, 'h-10 px-3', controlState, className)}
        {...props}
      >
        {children}
      </select>
    </FieldShell>
  )
}

type TextareaProps = TextareaHTMLAttributes<HTMLTextAreaElement> & FieldProps

export function Textarea({
  label,
  hint,
  error,
  success,
  className,
  id,
  ...props
}: TextareaProps) {
  const generated = useId()
  const textareaId = id ?? generated
  const messageId = `${textareaId}-message`
  return (
    <FieldShell
      label={label}
      hint={hint}
      error={error}
      success={success}
      inputId={textareaId}
      messageId={messageId}
    >
      <textarea
        id={textareaId}
        aria-invalid={error ? true : undefined}
        aria-describedby={error || success || hint ? messageId : undefined}
        className={cn(controlBase, 'min-h-24 px-3 py-2', controlState, className)}
        {...props}
      />
    </FieldShell>
  )
}
