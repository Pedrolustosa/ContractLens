import { zodResolver } from '@hookform/resolvers/zod'
import { useForm } from 'react-hook-form'
import { useTranslation } from 'react-i18next'
import { Link } from 'react-router-dom'

import { getErrorMessage } from '@/shared/lib/errors'
import { Alert } from '@/shared/ui/alert'
import { Button } from '@/shared/ui/button'
import { Input } from '@/shared/ui/input'

import { useLogin } from '../api/queries'
import { loginSchema, type LoginValues } from '../schemas/auth.schema'

interface LoginFormProps {
  onSuccess?: () => void
}

export function LoginForm({ onSuccess }: LoginFormProps) {
  const { t } = useTranslation()
  const login = useLogin()
  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<LoginValues>({
    resolver: zodResolver(loginSchema),
    defaultValues: { email: '', password: '' },
  })

  return (
    <form
      className="flex flex-col gap-4"
      onSubmit={handleSubmit((values) => {
        login.mutate(values, { onSuccess: () => onSuccess?.() })
      })}
      noValidate
    >
      <Input
        label={t('auth.email')}
        type="email"
        autoComplete="email"
        autoFocus
        error={errors.email?.message}
        {...register('email')}
      />
      <Input
        label={t('auth.password')}
        type="password"
        autoComplete="current-password"
        error={errors.password?.message}
        {...register('password')}
      />
      {login.isError && <Alert tone="error">{getErrorMessage(login.error)}</Alert>}
      <Button type="submit" isLoading={login.isPending}>
        {t('auth.signIn')}
      </Button>
      <p className="text-center text-sm text-fg-muted">
        {t('auth.noAccount')}{' '}
        <Link to="/cadastrar" className="font-medium text-brand hover:underline">
          {t('auth.register')}
        </Link>
      </p>
    </form>
  )
}
