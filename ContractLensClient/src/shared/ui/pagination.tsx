import { ChevronLeft, ChevronRight } from 'lucide-react'

import { Button } from './button'

interface PaginationProps {
  page: number
  pageSize: number
  total: number
  onPageChange: (page: number) => void
  labels: {
    previous: string
    next: string
    pageOf: (page: number, totalPages: number) => string
    totalItems: (total: number) => string
  }
}

export function Pagination({ page, pageSize, total, onPageChange, labels }: PaginationProps) {
  const totalPages = Math.max(1, Math.ceil(total / pageSize))
  const safePage = Math.min(Math.max(page, 1), totalPages)
  const canPrev = safePage > 1
  const canNext = safePage < totalPages

  return (
    <nav className="flex flex-wrap items-center justify-between gap-3" aria-label="pagination">
      <span className="text-sm text-fg-muted">{labels.totalItems(total)}</span>
      <div className="flex items-center gap-2">
        <Button
          variant="secondary"
          size="sm"
          disabled={!canPrev}
          aria-label={labels.previous}
          onClick={() => onPageChange(safePage - 1)}
        >
          <ChevronLeft className="size-4" aria-hidden />
        </Button>
        <span className="text-sm text-fg-muted tabular-nums">
          {labels.pageOf(safePage, totalPages)}
        </span>
        <Button
          variant="secondary"
          size="sm"
          disabled={!canNext}
          aria-label={labels.next}
          onClick={() => onPageChange(safePage + 1)}
        >
          <ChevronRight className="size-4" aria-hidden />
        </Button>
      </div>
    </nav>
  )
}
