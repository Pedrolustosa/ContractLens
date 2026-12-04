import { Link } from 'react-router-dom'

export function NotFoundPage() {
  return (
    <div className="mx-auto flex max-w-md flex-col items-center gap-4 py-16 text-center">
      <p className="text-5xl font-semibold text-brand-600">404</p>
      <h2 className="text-xl font-semibold">Page not found</h2>
      <p className="text-sm text-fg-muted">The address you opened does not exist or was moved.</p>
      <Link to="/" className="text-sm font-medium text-brand-600 underline">
        Back to dashboard
      </Link>
    </div>
  )
}
