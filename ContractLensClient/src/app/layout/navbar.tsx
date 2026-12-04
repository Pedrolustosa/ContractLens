import { LogOut, Menu, Moon, PanelLeft, Sun } from 'lucide-react'
import { useTranslation } from 'react-i18next'
import { useMatches, useNavigate } from 'react-router-dom'

import { UserAvatar, useSession, useSignOut } from '@/features/auth'
import { useDocumentTitle } from '@/shared/hooks/use-document-title'
import { LanguageSelect } from '@/shared/i18n/language-select'
import { Button } from '@/shared/ui/button'
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from '@/shared/ui/dropdown-menu'

import { useLayoutStore } from './layout.store'

export interface RouteHandle {
  titleKey?:
    | 'routes.dashboard'
    | 'routes.contracts'
    | 'routes.upload'
    | 'routes.analysis'
    | 'routes.financing'
    | 'routes.notFound'
    | 'routes.login'
    | 'routes.register'
}

function usePageTitle(): string {
  const { t } = useTranslation()
  const matches = useMatches()
  for (const match of [...matches].reverse()) {
    const titleKey = (match.handle as RouteHandle | undefined)?.titleKey
    if (titleKey) return t(titleKey)
  }
  return t('app.name')
}

function ThemeToggle() {
  const { t } = useTranslation()
  const theme = useLayoutStore((state) => state.theme)
  const toggleTheme = useLayoutStore((state) => state.toggleTheme)
  const isDark = theme === 'dark'
  return (
    <Button
      variant="ghost"
      size="icon"
      onClick={toggleTheme}
      aria-label={isDark ? t('theme.enableLight') : t('theme.enableDark')}
    >
      {isDark ? <Sun className="size-5" aria-hidden /> : <Moon className="size-5" aria-hidden />}
    </Button>
  )
}

function UserMenu() {
  const { t } = useTranslation()
  const navigate = useNavigate()
  const user = useSession((state) => state.user)
  const signOut = useSignOut()

  if (!user) return null

  return (
    <DropdownMenu>
      <DropdownMenuTrigger asChild>
        <button
          type="button"
          aria-label={t('auth.userMenu')}
          className="cursor-pointer rounded-full focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-focus-ring"
        >
          <UserAvatar name={user.email} />
        </button>
      </DropdownMenuTrigger>
      <DropdownMenuContent>
        <DropdownMenuLabel>{user.email}</DropdownMenuLabel>
        <DropdownMenuSeparator />
        <DropdownMenuItem
          onSelect={() => {
            signOut()
            void navigate('/entrar', { replace: true })
          }}
        >
          <LogOut className="size-4" aria-hidden /> {t('auth.signOut')}
        </DropdownMenuItem>
      </DropdownMenuContent>
    </DropdownMenu>
  )
}

export function Navbar() {
  const { t } = useTranslation()
  const title = usePageTitle()
  useDocumentTitle(title)
  const collapsed = useLayoutStore((state) => state.sidebarCollapsed)
  const toggleCollapsed = useLayoutStore((state) => state.toggleSidebarCollapsed)
  const setMobileOpen = useLayoutStore((state) => state.setMobileSidebarOpen)

  return (
    <header className="flex h-navbar shrink-0 items-center gap-2 border-b border-border bg-surface-raised px-3 lg:px-6">
      <Button
        variant="ghost"
        size="icon"
        className="lg:hidden"
        aria-label={t('nav.openMenu')}
        onClick={() => setMobileOpen(true)}
      >
        <Menu className="size-5" aria-hidden />
      </Button>
      <Button
        variant="ghost"
        size="icon"
        className="hidden lg:inline-flex"
        aria-label={collapsed ? t('nav.expandSidebar') : t('nav.collapseSidebar')}
        aria-controls="sidebar"
        aria-expanded={!collapsed}
        onClick={toggleCollapsed}
      >
        <PanelLeft className="size-5" aria-hidden />
      </Button>
      <h1 className="min-w-0 flex-1 truncate text-lg font-semibold tracking-tight">{title}</h1>
      <LanguageSelect className="hidden sm:inline-flex" />
      <ThemeToggle />
      <UserMenu />
    </header>
  )
}
