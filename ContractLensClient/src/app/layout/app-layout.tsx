import { Scale } from 'lucide-react'
import { Suspense, useEffect } from 'react'
import { useTranslation } from 'react-i18next'
import { Outlet, useNavigate } from 'react-router-dom'

import { useSession } from '@/features/auth'
import { LanguageSelect } from '@/shared/i18n/language-select'
import { setUnauthorizedHandler } from '@/shared/lib/http'
import { Spinner } from '@/shared/ui/spinner'

import { queryClient } from '../query-client'
import { Navbar } from './navbar'
import { Sidebar } from './sidebar'

export function AppLayout() {
  const { t } = useTranslation()
  const navigate = useNavigate()
  const signOut = useSession((state) => state.signOut)

  useEffect(() => {
    setUnauthorizedHandler(() => {
      signOut()
      queryClient.clear()
      void navigate('/entrar', {
        replace: true,
        state: {
          from: `${window.location.pathname}${window.location.search}`,
          sessionExpired: true,
        },
      })
    })
    return () => setUnauthorizedHandler(null)
  }, [navigate, signOut])

  return (
    <div className="flex h-full bg-surface text-fg">
      <a
        href="#content"
        className="sr-only focus:not-sr-only focus:fixed focus:top-2 focus:left-2 focus:z-50 focus:rounded-lg focus:bg-brand focus:px-4 focus:py-2 focus:text-brand-fg"
      >
        {t('app.skipToContent')}
      </a>
      <Sidebar />
      <div className="flex min-w-0 flex-1 flex-col">
        <Navbar />
        <main id="content" tabIndex={-1} className="min-h-0 flex-1 overflow-y-auto p-4 lg:p-6">
          <Suspense fallback={<Spinner className="p-4" />}>
            <Outlet />
          </Suspense>
        </main>
        <div
          role="note"
          aria-label={t('app.disclaimerLabel')}
          className="flex shrink-0 items-center gap-2 border-t border-warning-soft-border bg-warning-soft px-4 py-2.5 text-xs text-warning-soft-fg"
        >
          <Scale className="size-4 shrink-0" aria-hidden />
          <p className="min-w-0 flex-1">{t('app.disclaimer')}</p>
          <LanguageSelect className="sm:hidden" />
        </div>
      </div>
    </div>
  )
}
