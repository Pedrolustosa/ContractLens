import { useTranslation } from 'react-i18next'

import { RedirectIfAuthenticated, RegisterForm } from '@/features/auth'
import { Card, CardBody, CardHeader } from '@/shared/ui/card'

export function RegisterPage() {
  const { t } = useTranslation()
  return (
    <RedirectIfAuthenticated>
      <div className="flex min-h-dvh items-center justify-center bg-surface p-4">
        <Card className="w-full max-w-md">
          <CardHeader
            title={t('auth.registerTitle')}
            description={t('auth.registerDescription')}
          />
          <CardBody>
            <RegisterForm />
          </CardBody>
        </Card>
      </div>
    </RedirectIfAuthenticated>
  )
}
