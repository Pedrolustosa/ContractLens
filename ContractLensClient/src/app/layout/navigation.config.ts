import { FileText, LayoutDashboard, Upload, type LucideIcon } from 'lucide-react'

export interface NavItem {
  to: string
  labelKey: 'nav.dashboard' | 'nav.contracts' | 'nav.upload'
  icon: LucideIcon
  permission?: string
  end?: boolean
}

export const navigationItems: readonly NavItem[] = [
  { to: '/', labelKey: 'nav.dashboard', icon: LayoutDashboard, end: true },
  { to: '/contracts', labelKey: 'nav.contracts', icon: FileText },
  { to: '/upload', labelKey: 'nav.upload', icon: Upload },
]
