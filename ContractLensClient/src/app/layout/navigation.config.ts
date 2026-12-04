import { FileText, LayoutDashboard, Upload, type LucideIcon } from 'lucide-react'

export interface NavItem {
  /** Rota de destino. */
  to: string
  label: string
  icon: LucideIcon
  /** Permissão opcional; sem ela o item é público. */
  permission?: string
  /** Marca o item ativo apenas na rota exata. */
  end?: boolean
}

/**
 * Fonte única da navegação: para adicionar uma tela à sidebar, inclua um item aqui
 * (e a rota correspondente em `router.tsx`).
 */
export const navigationItems: readonly NavItem[] = [
  { to: '/', label: 'Painel', icon: LayoutDashboard, end: true },
  { to: '/contratos', label: 'Contratos', icon: FileText },
  { to: '/enviar', label: 'Enviar contrato', icon: Upload },
]
