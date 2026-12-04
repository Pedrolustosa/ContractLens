import { Scale } from 'lucide-react'
import { Suspense } from 'react'
import { Outlet } from 'react-router-dom'

import { DISCLAIMER } from '@/shared/config/constants'
import { Spinner } from '@/shared/ui/spinner'

import { Navbar } from './navbar'
import { Sidebar } from './sidebar'

export function AppLayout() {
  return (
    <div className="flex h-full bg-surface text-fg">
      <a
        href="#conteudo"
        className="sr-only focus:not-sr-only focus:fixed focus:top-2 focus:left-2 focus:z-50 focus:rounded-lg focus:bg-brand-600 focus:px-4 focus:py-2 focus:text-white"
      >
        Ir para o conteúdo
      </a>
      <Sidebar />
      <div className="flex min-w-0 flex-1 flex-col">
        <Navbar />
        <main id="conteudo" tabIndex={-1} className="min-h-0 flex-1 overflow-y-auto p-4 lg:p-8">
          <Suspense fallback={<Spinner className="p-4" />}>
            <Outlet />
          </Suspense>
        </main>
        <div
          role="note"
          aria-label="Aviso legal"
          className="flex shrink-0 items-center gap-2 border-t border-border-subtle bg-amber-50 px-4 py-2 text-xs text-amber-900 dark:bg-amber-950/40 dark:text-amber-100"
        >
          <Scale className="size-4 shrink-0" aria-hidden />
          <p>{DISCLAIMER}</p>
        </div>
      </div>
    </div>
  )
}
