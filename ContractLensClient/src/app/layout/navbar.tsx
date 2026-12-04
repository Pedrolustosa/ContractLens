import { LogOut, Menu, Moon, PanelLeft, Settings, Sun, UserRound } from 'lucide-react'
import { useMatches } from 'react-router-dom'

import { UserAvatar, useSession } from '@/features/auth'
import { useDocumentTitle } from '@/shared/hooks/use-document-title'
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
  title?: string
}

function usePageTitle(): string {
  const matches = useMatches()
  for (const match of [...matches].reverse()) {
    const title = (match.handle as RouteHandle | undefined)?.title
    if (title) return title
  }
  return 'ContractLens'
}

function ThemeToggle() {
  const theme = useLayoutStore((state) => state.theme)
  const toggleTheme = useLayoutStore((state) => state.toggleTheme)
  const isDark = theme === 'dark'
  return (
    <Button
      variant="ghost"
      size="icon"
      onClick={toggleTheme}
      aria-label={isDark ? 'Ativar tema claro' : 'Ativar tema escuro'}
    >
      {isDark ? <Sun className="size-5" aria-hidden /> : <Moon className="size-5" aria-hidden />}
    </Button>
  )
}

function UserMenu() {
  const user = useSession((state) => state.user)
  const signOut = useSession((state) => state.signOut)
  const signInAsDefault = useSession((state) => state.signInAsDefault)

  if (!user) {
    return (
      <Button size="sm" onClick={signInAsDefault}>
        Entrar
      </Button>
    )
  }
  return (
    <DropdownMenu>
      <DropdownMenuTrigger asChild>
        <button
          type="button"
          aria-label="Menu do usuário"
          className="cursor-pointer rounded-full focus-visible:outline-2"
        >
          <UserAvatar name={user.name} />
        </button>
      </DropdownMenuTrigger>
      <DropdownMenuContent>
        <DropdownMenuLabel>{user.email}</DropdownMenuLabel>
        <DropdownMenuItem disabled>
          <UserRound className="size-4" aria-hidden /> Meu perfil
        </DropdownMenuItem>
        <DropdownMenuItem disabled>
          <Settings className="size-4" aria-hidden /> Configurações
        </DropdownMenuItem>
        <DropdownMenuSeparator />
        <DropdownMenuItem onSelect={signOut}>
          <LogOut className="size-4" aria-hidden /> Sair
        </DropdownMenuItem>
      </DropdownMenuContent>
    </DropdownMenu>
  )
}

export function Navbar() {
  const title = usePageTitle()
  useDocumentTitle(title)
  const collapsed = useLayoutStore((state) => state.sidebarCollapsed)
  const toggleCollapsed = useLayoutStore((state) => state.toggleSidebarCollapsed)
  const setMobileOpen = useLayoutStore((state) => state.setMobileSidebarOpen)

  return (
    <header className="flex h-navbar shrink-0 items-center gap-2 border-b border-border-subtle bg-surface-raised px-3 lg:px-6">
      <Button
        variant="ghost"
        size="icon"
        className="lg:hidden"
        aria-label="Abrir menu"
        onClick={() => setMobileOpen(true)}
      >
        <Menu className="size-5" aria-hidden />
      </Button>
      <Button
        variant="ghost"
        size="icon"
        className="hidden lg:inline-flex"
        aria-label={collapsed ? 'Expandir menu lateral' : 'Recolher menu lateral'}
        aria-controls="sidebar"
        aria-expanded={!collapsed}
        onClick={toggleCollapsed}
      >
        <PanelLeft className="size-5" aria-hidden />
      </Button>
      <h1 className="min-w-0 flex-1 truncate text-lg font-semibold">{title}</h1>
      <ThemeToggle />
      <UserMenu />
    </header>
  )
}
