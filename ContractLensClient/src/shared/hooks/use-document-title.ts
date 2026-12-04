import { useEffect } from 'react'

import { APP_NAME } from '@/shared/config/constants'

export function useDocumentTitle(title: string | undefined): void {
  useEffect(() => {
    document.title = title ? `${title} · ${APP_NAME}` : APP_NAME
  }, [title])
}
