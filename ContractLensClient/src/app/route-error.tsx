import { isRouteErrorResponse, Link, useRouteError } from 'react-router-dom'

import { getErrorMessage } from '@/shared/lib/errors'
import { Alert } from '@/shared/ui/alert'

export function RouteError() {
  const error = useRouteError()
  const message = isRouteErrorResponse(error)
    ? `${error.status} — ${error.statusText}`
    : getErrorMessage(error)
  return (
    <div className="mx-auto flex max-w-xl flex-col gap-4 py-10">
      <Alert tone="error" title="Something went wrong nesta tela">
        {message}
      </Alert>
      <Link to="/" className="text-sm font-medium text-brand-600 underline">
        Back to dashboard
      </Link>
    </div>
  )
}
