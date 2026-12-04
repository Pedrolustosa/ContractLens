import { FileText, LayoutDashboard, Upload, type LucideIcon } from 'lucide-react'

export interface NavItem {
  to: string
  label: string
  icon: LucideIcon

  permission?: string

  end?: boolean
}

export const navigationItems: readonly NavItem[] = [
  { to: '/', label: 'Painel', icon: LayoutDashboard, end: true },
  { to: '/contratos', label: 'Contratos', icon: FileText },
  { to: '/enviar', label: 'Enviar contrato', icon: Upload },
]
