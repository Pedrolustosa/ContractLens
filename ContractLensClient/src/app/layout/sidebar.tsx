import * as Dialog from '@radix-ui/react-dialog'
import { Search } from 'lucide-react'
import { useTranslation } from 'react-i18next'
import { NavLink } from 'react-router-dom'

import { useCan } from '@/features/auth'
import { APP_NAME } from '@/shared/config/constants'
import { cn } from '@/shared/lib/cn'

import { useLayoutStore } from './layout.store'
import { navigationItems, type NavItem } from './navigation.config'

function Brand({ collapsed }: { collapsed: boolean }) {
  return (
    <div className="flex h-navbar items-center gap-3 border-b border-border px-4">
      <span className="inline-flex size-9 shrink-0 items-center justify-center rounded-lg bg-brand text-brand-fg shadow-xs">
        <Search className="size-5" aria-hidden />
      </span>
      {!collapsed && (
        <span className="text-lg font-semibold tracking-tight text-fg">{APP_NAME}</span>
      )}
    </div>
  )
}

function SidebarLink({
  item,
  collapsed,
  onNavigate,
}: {
  item: NavItem
  collapsed: boolean
  onNavigate?: () => void
}) {
  const { t } = useTranslation()
  const allowed = useCan(item.permission)
  if (!allowed) return null
  const Icon = item.icon
  const label = t(item.labelKey)
  return (
    <li>
      <NavLink
        to={item.to}
        end={item.end}
        onClick={onNavigate}
        aria-label={collapsed ? label : undefined}
        title={collapsed ? label : undefined}
        className={({ isActive }) =>
          cn(
            'flex h-11 min-h-11 items-center gap-3 rounded-lg px-3 text-sm font-medium transition-colors duration-150',
            collapsed && 'justify-center px-0',
            isActive
              ? 'bg-brand text-brand-fg shadow-xs'
              : 'text-fg-muted hover:bg-surface-muted hover:text-fg',
          )
        }
      >
        <Icon className="size-5 shrink-0" aria-hidden />
        {!collapsed && <span>{label}</span>}
      </NavLink>
    </li>
  )
}

function SidebarContent({
  collapsed,
  onNavigate,
}: {
  collapsed: boolean
  onNavigate?: () => void
}) {
  const { t } = useTranslation()
  return (
    <>
      <Brand collapsed={collapsed} />
      <nav aria-label={t('nav.main')} className="flex-1 overflow-y-auto p-3">
        <ul className="flex flex-col gap-1">
          {navigationItems.map((item) => (
            <SidebarLink key={item.to} item={item} collapsed={collapsed} onNavigate={onNavigate} />
          ))}
        </ul>
      </nav>
    </>
  )
}

export function Sidebar() {
  const { t } = useTranslation()
  const collapsed = useLayoutStore((state) => state.sidebarCollapsed)
  const mobileOpen = useLayoutStore((state) => state.mobileSidebarOpen)
  const setMobileOpen = useLayoutStore((state) => state.setMobileSidebarOpen)

  return (
    <>
      <aside
        id="sidebar"
        data-testid="sidebar"
        data-collapsed={collapsed}
        className={cn(
          'hidden shrink-0 flex-col border-r border-border bg-surface-raised transition-[width] duration-200 lg:flex',
          collapsed ? 'w-sidebar-collapsed' : 'w-sidebar',
        )}
      >
        <SidebarContent collapsed={collapsed} />
      </aside>

      <Dialog.Root open={mobileOpen} onOpenChange={setMobileOpen}>
        <Dialog.Portal>
          <Dialog.Overlay className="fixed inset-0 z-40 bg-fg/40 backdrop-blur-[1px] lg:hidden" />
          <Dialog.Content
            aria-describedby={undefined}
            className="fixed inset-y-0 left-0 z-50 flex w-sidebar max-w-[85vw] flex-col bg-surface-raised shadow-md lg:hidden"
          >
            <Dialog.Title className="sr-only">{t('nav.menu')}</Dialog.Title>
            <SidebarContent collapsed={false} onNavigate={() => setMobileOpen(false)} />
          </Dialog.Content>
        </Dialog.Portal>
      </Dialog.Root>
    </>
  )
}
