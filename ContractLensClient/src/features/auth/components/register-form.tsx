import { zodResolver } from '@hookform/resolvers/zod'
import { useForm } from 'react-hook-form'
import { useTranslation } from 'react-i18next'
import { Link, useNavigate } from 'react-router-dom'

import { getErrorMessage } from '@/shared/lib/errors'
import { Alert } from '@/shared/ui/alert'
import { Button } from '@/shared/ui/button'
import { Input } from '@/shared/ui/input'

import { useLogin, useRegister } from '../api/queries'
import { registerSchema, type RegisterValues } from '../schemas/auth.schema'

export function RegisterForm() {
  const { t } = useTranslation()
  const navigate = useNavigate()
  const registerUser = useRegister()
  const login = useLogin()
  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<RegisterValues>({
    resolver: zodResolver(registerSchema),
    defaultValues: { email: '', password: '', confirmPassword: '' },
  })
  const pending = registerUser.isPending || login.isPending
  const error = registerUser.error ?? login.error

  return (
    <form
      className="flex flex-col gap-4"
      onSubmit={handleSubmit(async (values) => {
        await registerUser.mutateAsync({
          email: values.email,
          password: values.password,
        })
        await login.mutateAsync({ email: values.email, password: values.password })
        void navigate('/', { replace: true })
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
        autoComplete="new-password"
        error={errors.password?.message}
        {...register('password')}
      />
      <Input
        label={t('auth.confirmPassword')}
        type="password"
        autoComplete="new-password"
        error={errors.confirmPassword?.message}
        {...register('confirmPassword')}
      />
      {error && <Alert tone="error">{getErrorMessage(error)}</Alert>}
      <Button type="submit" isLoading={pending}>
        {t('auth.createAccount')}
      </Button>
      <p className="text-center text-sm text-fg-muted">
        {t('auth.hasAccount')}{' '}
        <Link to="/entrar" className="font-medium text-brand hover:underline">
          {t('auth.signIn')}
        </Link>
      </p>
    </form>
  )
}
