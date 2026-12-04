import { useTranslation } from 'react-i18next'
import { useLocation, useNavigate } from 'react-router-dom'

import { LoginForm, RedirectIfAuthenticated } from '@/features/auth'
import { Card, CardBody, CardHeader } from '@/shared/ui/card'

export function LoginPage() {
  const { t } = useTranslation()
  const navigate = useNavigate()
  const location = useLocation()
  const from =
    typeof location.state === 'object' &&
    location.state !== null &&
    'from' in location.state &&
    typeof (location.state as { from?: unknown }).from === 'string'
      ? (location.state as { from: string }).from
      : '/'
  const expired =
    typeof location.state === 'object' &&
    location.state !== null &&
    'sessionExpired' in location.state &&
    Boolean((location.state as { sessionExpired?: unknown }).sessionExpired)

  return (
    <RedirectIfAuthenticated>
      <div className="flex min-h-dvh items-center justify-center bg-surface p-4">
        <Card className="w-full max-w-md">
          <CardHeader title={t('auth.loginTitle')} description={t('auth.loginDescription')} />
          <CardBody className="flex flex-col gap-4">
            {expired && (
              <p className="rounded-lg border border-warning-soft-border bg-warning-soft px-3 py-2 text-sm text-warning-soft-fg">
                {t('auth.sessionExpired')}
              </p>
            )}
            <LoginForm onSuccess={() => navigate(from || '/', { replace: true })} />
          </CardBody>
        </Card>
      </div>
    </RedirectIfAuthenticated>
  )
}
