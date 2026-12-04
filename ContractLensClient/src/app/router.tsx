import type { ComponentType } from 'react'
import { createBrowserRouter, type RouteObject } from 'react-router-dom'

import { RequireAuth } from '@/features/auth'

import { AppLayout } from './layout/app-layout'
import type { RouteHandle } from './layout/navbar'
import { RouteError } from './route-error'

const lazyPage =
  <T extends Record<string, ComponentType>>(load: () => Promise<T>, name: keyof T) =>
  async () => ({ Component: (await load())[name] })

const page = (titleKey: RouteHandle['titleKey']): { handle: RouteHandle } => ({
  handle: { titleKey },
})

export const routes: RouteObject[] = [
  {
    path: '/entrar',
    ...page('routes.login'),
    lazy: lazyPage(() => import('@/pages/login-page'), 'LoginPage'),
  },
  {
    path: '/cadastrar',
    ...page('routes.register'),
    lazy: lazyPage(() => import('@/pages/register-page'), 'RegisterPage'),
  },
  {
    path: '/',
    element: (
      <RequireAuth>
        <AppLayout />
      </RequireAuth>
    ),
    children: [
      {
        errorElement: <RouteError />,
        children: [
          {
            index: true,
            ...page('routes.dashboard'),
            lazy: lazyPage(() => import('@/pages/dashboard-page'), 'DashboardPage'),
          },
          {
            path: 'contracts',
            ...page('routes.contracts'),
            lazy: lazyPage(() => import('@/pages/contracts-page'), 'ContractsPage'),
          },
          {
            path: 'upload',
            ...page('routes.upload'),
            lazy: lazyPage(() => import('@/pages/upload-page'), 'UploadPage'),
          },
          {
            path: 'analyses/:analysisId',
            ...page('routes.analysis'),
            lazy: lazyPage(() => import('@/pages/analysis-page'), 'AnalysisPage'),
          },
          {
            path: 'analyses/:analysisId/financing',
            ...page('routes.financing'),
            lazy: lazyPage(() => import('@/pages/financing-page'), 'FinancingPage'),
          },
          {
            path: '*',
            ...page('routes.notFound'),
            lazy: lazyPage(() => import('@/pages/not-found-page'), 'NotFoundPage'),
          },
        ],
      },
    ],
  },
]

export const router = createBrowserRouter(routes)
