import { LogOut, Menu, Moon, PanelLeft, Settings, Sun, UserRound } from 'lucide-react'
import { useTranslation } from 'react-i18next'
import { useMatches } from 'react-router-dom'

import { UserAvatar, useSession } from '@/features/auth'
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
  const user = useSession((state) => state.user)
  const signOut = useSession((state) => state.signOut)
  const signInAsDefault = useSession((state) => state.signInAsDefault)

  if (!user) {
    return (
      <Button size="sm" onClick={signInAsDefault}>
        {t('auth.signIn')}
      </Button>
    )
  }
  return (
    <DropdownMenu>
      <DropdownMenuTrigger asChild>
        <button
          type="button"
          aria-label={t('auth.userMenu')}
          className="cursor-pointer rounded-full focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-focus-ring"
        >
          <UserAvatar name={user.name} />
        </button>
      </DropdownMenuTrigger>
      <DropdownMenuContent>
        <DropdownMenuLabel>{user.email}</DropdownMenuLabel>
        <DropdownMenuItem disabled>
          <UserRound className="size-4" aria-hidden /> {t('auth.myProfile')}
        </DropdownMenuItem>
        <DropdownMenuItem disabled>
          <Settings className="size-4" aria-hidden /> {t('auth.settings')}
        </DropdownMenuItem>
        <DropdownMenuSeparator />
        <DropdownMenuItem onSelect={signOut}>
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
