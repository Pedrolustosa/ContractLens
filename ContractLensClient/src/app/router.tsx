import type { ComponentType } from 'react'
import { createBrowserRouter, type RouteObject } from 'react-router-dom'

import { AppLayout } from './layout/app-layout'
import type { RouteHandle } from './layout/navbar'
import { RouteError } from './route-error'

/** Carrega a página sob demanda (code splitting por rota). */
const lazyPage =
  <T extends Record<string, ComponentType>>(load: () => Promise<T>, name: keyof T) =>
  async () => ({ Component: (await load())[name] })

const page = (title: string): { handle: RouteHandle } => ({ handle: { title } })

export const routes: RouteObject[] = [
  {
    path: '/',
    element: <AppLayout />,
    children: [
      {
        errorElement: <RouteError />,
        children: [
          {
            index: true,
            ...page('Painel'),
            lazy: lazyPage(() => import('@/pages/dashboard-page'), 'DashboardPage'),
          },
          {
            path: 'contratos',
            ...page('Contratos'),
            lazy: lazyPage(() => import('@/pages/contracts-page'), 'ContractsPage'),
          },
          {
            path: 'enviar',
            ...page('Enviar contrato'),
            lazy: lazyPage(() => import('@/pages/upload-page'), 'UploadPage'),
          },
          {
            path: 'analises/:analysisId',
            ...page('Análise do contrato'),
            lazy: lazyPage(() => import('@/pages/analysis-page'), 'AnalysisPage'),
          },
          {
            path: 'analises/:analysisId/financiamento',
            ...page('Financiamento'),
            lazy: lazyPage(() => import('@/pages/financing-page'), 'FinancingPage'),
          },
          {
            path: '*',
            ...page('Página não encontrada'),
            lazy: lazyPage(() => import('@/pages/not-found-page'), 'NotFoundPage'),
          },
        ],
      },
    ],
  },
]

export const router = createBrowserRouter(routes)
