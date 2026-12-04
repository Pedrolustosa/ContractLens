import type { ComponentType } from 'react'
import { createBrowserRouter, type RouteObject } from 'react-router-dom'

import { AppLayout } from './layout/app-layout'
import type { RouteHandle } from './layout/navbar'
import { RouteError } from './route-error'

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
            ...page('Dashboard'),
            lazy: lazyPage(() => import('@/pages/dashboard-page'), 'DashboardPage'),
          },
          {
            path: 'contracts',
            ...page('Contracts'),
            lazy: lazyPage(() => import('@/pages/contracts-page'), 'ContractsPage'),
          },
          {
            path: 'upload',
            ...page('Upload contract'),
            lazy: lazyPage(() => import('@/pages/upload-page'), 'UploadPage'),
          },
          {
            path: 'analyses/:analysisId',
            ...page('Contract analysis'),
            lazy: lazyPage(() => import('@/pages/analysis-page'), 'AnalysisPage'),
          },
          {
            path: 'analyses/:analysisId/financing',
            ...page('Financing'),
            lazy: lazyPage(() => import('@/pages/financing-page'), 'FinancingPage'),
          },
          {
            path: '*',
            ...page('Page not found'),
            lazy: lazyPage(() => import('@/pages/not-found-page'), 'NotFoundPage'),
          },
        ],
      },
    ],
  },
]

export const router = createBrowserRouter(routes)
