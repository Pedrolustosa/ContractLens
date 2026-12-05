import { ChevronLeft, ChevronRight } from 'lucide-react'
import { useEffect, useState } from 'react'
import { useTranslation } from 'react-i18next'
import { Document, Page, pdfjs } from 'react-pdf'
import 'react-pdf/dist/Page/TextLayer.css'

import { useContainerWidth } from '@/shared/hooks/use-container-width'
import { cn } from '@/shared/lib/cn'
import { Alert } from '@/shared/ui/alert'
import { Button } from '@/shared/ui/button'
import { Spinner } from '@/shared/ui/spinner'

import type { Highlight, RiskLevel } from '../types'

pdfjs.GlobalWorkerOptions.workerSrc = new URL(
  'pdfjs-dist/build/pdf.worker.min.mjs',
  import.meta.url,
).toString()

const HIGHLIGHT_STYLES: Record<RiskLevel, string> = {
  high: 'border-danger-500 bg-danger-500',
  medium: 'border-warning-500 bg-warning-500',
  low: 'border-success-500 bg-success-500',
}

interface PdfViewerProps {
  fileUrl: string
  page: number
  onPageChange: (page: number) => void
  highlights: Highlight[]
  selectedClauseId: string | null
}

export function PdfViewer({
  fileUrl,
  page,
  onPageChange,
  highlights,
  selectedClauseId,
}: PdfViewerProps) {
  const { t } = useTranslation()
  const [numPages, setNumPages] = useState(0)
  const [containerWidth, containerRef] = useContainerWidth()
  const safePage = numPages > 0 ? Math.min(Math.max(page, 1), numPages) : Math.max(page, 1)
  const pageHighlights = highlights.filter((highlight) => highlight.page === safePage)
  const pageWidth = Math.max((containerWidth || 640) - 16, 240)

  useEffect(() => {
    if (numPages > 0 && page > numPages) onPageChange(numPages)
  }, [numPages, page, onPageChange])

  return (
    <div className="flex flex-col gap-3">
      <div className="flex items-center justify-between">
        <Button
          variant="secondary"
          size="sm"
          aria-label={t('analysis.prevPage')}
          disabled={safePage <= 1}
          onClick={() => onPageChange(safePage - 1)}
        >
          <ChevronLeft className="size-4" aria-hidden />
        </Button>
        <p className="text-sm text-fg-muted" aria-live="polite">
          {t('analysis.pageOf', { page: safePage, total: numPages || '…' })}
        </p>
        <Button
          variant="secondary"
          size="sm"
          aria-label={t('analysis.nextPage')}
          disabled={numPages === 0 || safePage >= numPages}
          onClick={() => onPageChange(safePage + 1)}
        >
          <ChevronRight className="size-4" aria-hidden />
        </Button>
      </div>

      <div
        ref={containerRef}
        className="overflow-auto rounded-lg border border-border bg-surface-muted p-2"
      >
        <Document
          file={fileUrl}
          suspense={false}
          loading={<Spinner label={t('analysis.loadingPdf')} className="p-6" />}
          error={<Alert tone="error">{t('analysis.pdfError')}</Alert>}
          onLoadSuccess={({ numPages: total }) => {
            setNumPages((current) => (current === total ? current : total))
          }}
        >
          <div className="relative mx-auto w-fit shadow">
            <Page
              pageNumber={safePage}
              width={pageWidth}
              renderAnnotationLayer={false}
              suspense={false}
            />
            {pageHighlights.map((highlight) => {
              const selected = highlight.clauseId === selectedClauseId
              return (
                <div
                  key={highlight.id}
                  aria-hidden
                  data-testid="pdf-highlight"
                  data-selected={selected}
                  className={cn(
                    'pointer-events-none absolute rounded-sm border',
                    HIGHLIGHT_STYLES[highlight.risk],
                    selected ? 'z-10 border-2 opacity-60 ring-2 ring-brand-500' : 'opacity-15',
                  )}
                  style={{
                    left: `${(highlight.x0 / highlight.pageWidth) * 100}%`,
                    top: `${(highlight.top / highlight.pageHeight) * 100}%`,
                    width: `${((highlight.x1 - highlight.x0) / highlight.pageWidth) * 100}%`,
                    height: `${((highlight.bottom - highlight.top) / highlight.pageHeight) * 100}%`,
                  }}
                />
              )
            })}
          </div>
        </Document>
      </div>
    </div>
  )
}
