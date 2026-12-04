import { FileText, LayoutDashboard, Upload, type LucideIcon } from 'lucide-react'

export interface NavItem {
  to: string
  label: string
  icon: LucideIcon
  permission?: string
  end?: boolean
}

export const navigationItems: readonly NavItem[] = [
  { to: '/', label: 'Dashboard', icon: LayoutDashboard, end: true },
  { to: '/contracts', label: 'Contracts', icon: FileText },
  { to: '/upload', label: 'Upload contract', icon: Upload },
]
