import { create } from 'zustand'
import { persist } from 'zustand/middleware'

export type Theme = 'light' | 'dark'

interface LayoutState {
  sidebarCollapsed: boolean
  mobileSidebarOpen: boolean
  theme: Theme
  toggleSidebarCollapsed: () => void
  setMobileSidebarOpen: (open: boolean) => void
  toggleTheme: () => void
}

function prefersDark(): boolean {
  return typeof matchMedia === 'function' && matchMedia('(prefers-color-scheme: dark)').matches
}

/** Dark mode por classe: aplicado direto na ação do store, sem efeitos colaterais em componentes. */
function applyTheme(theme: Theme): void {
  document.documentElement.classList.toggle('dark', theme === 'dark')
}

export const useLayoutStore = create<LayoutState>()(
  persist(
    (set, get) => ({
      sidebarCollapsed: false,
      mobileSidebarOpen: false,
      theme: prefersDark() ? 'dark' : 'light',
      toggleSidebarCollapsed: () => set((state) => ({ sidebarCollapsed: !state.sidebarCollapsed })),
      setMobileSidebarOpen: (open) => set({ mobileSidebarOpen: open }),
      toggleTheme: () => {
        const next: Theme = get().theme === 'dark' ? 'light' : 'dark'
        applyTheme(next)
        set({ theme: next })
      },
    }),
    {
      name: 'contractlens-layout',
      partialize: ({ sidebarCollapsed, theme }) => ({ sidebarCollapsed, theme }),
      onRehydrateStorage: () => (state) => {
        if (state) applyTheme(state.theme)
      },
    },
  ),
)
