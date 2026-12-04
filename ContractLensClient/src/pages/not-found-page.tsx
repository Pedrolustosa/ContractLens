import { useTranslation } from 'react-i18next'
import { Link } from 'react-router-dom'

import { linkButtonClassName } from '@/shared/ui/button-styles'

export function NotFoundPage() {
  const { t } = useTranslation()
  return (
    <div className="mx-auto flex max-w-md flex-col items-center gap-4 py-16 text-center">
      <p className="text-5xl font-semibold tabular-nums text-brand">404</p>
      <h2 className="text-xl font-semibold tracking-tight">{t('notFound.title')}</h2>
      <p className="text-sm text-fg-muted">{t('notFound.body')}</p>
      <Link to="/" className={linkButtonClassName('primary', 'md')}>
        {t('common.backToDashboard')}
      </Link>
    </div>
  )
}
