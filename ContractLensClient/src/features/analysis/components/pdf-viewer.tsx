import { ChevronLeft, ChevronRight } from 'lucide-react'
import { useState } from 'react'
import { Document, Page, pdfjs } from 'react-pdf'
import 'react-pdf/dist/Page/TextLayer.css'

import { useContainerWidth } from '@/shared/hooks/use-container-width'
import { cn } from '@/shared/lib/cn'
import { Alert } from '@/shared/ui/alert'
import { Button } from '@/shared/ui/button'
import { Spinner } from '@/shared/ui/spinner'

import type { Clause, Highlight, RiskLevel } from '../types'

pdfjs.GlobalWorkerOptions.workerSrc = new URL(
  'pdfjs-dist/build/pdf.worker.min.mjs',
  import.meta.url,
).toString()

const HIGHLIGHT_STYLES: Record<RiskLevel, string> = {
  high: 'border-red-500 bg-red-500',
  medium: 'border-amber-500 bg-amber-500',
  low: 'border-emerald-500 bg-emerald-500',
}

/** Converte as evidências das cláusulas em retângulos de destaque. */
export function toHighlights(clauses: Clause[]): Highlight[] {
  return clauses.flatMap((clause) =>
    clause.evidences.map((evidence) => ({
      id: `${clause.id}:${evidence.chunk_id}`,
      clauseId: clause.id,
      risk: clause.risk,
      page: evidence.page,
      x0: evidence.x0,
      top: evidence.top,
      x1: evidence.x1,
      bottom: evidence.bottom,
      pageWidth: evidence.page_width,
      pageHeight: evidence.page_height,
    })),
  )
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
  const [numPages, setNumPages] = useState(0)
  const [containerWidth, containerRef] = useContainerWidth()
  const pageHighlights = highlights.filter((highlight) => highlight.page === page)

  return (
    <div className="flex flex-col gap-3">
      <div className="flex items-center justify-between">
        <Button
          variant="secondary"
          size="sm"
          aria-label="Página anterior"
          disabled={page <= 1}
          onClick={() => onPageChange(page - 1)}
        >
          <ChevronLeft className="size-4" aria-hidden />
        </Button>
        <p className="text-sm text-fg-muted" aria-live="polite">
          Página {page} de {numPages || '…'}
        </p>
        <Button
          variant="secondary"
          size="sm"
          aria-label="Próxima página"
          disabled={numPages === 0 || page >= numPages}
          onClick={() => onPageChange(page + 1)}
        >
          <ChevronRight className="size-4" aria-hidden />
        </Button>
      </div>

      <div
        ref={containerRef}
        className="overflow-auto rounded-lg border border-border-subtle bg-surface-muted p-2"
      >
        <Document
          file={fileUrl}
          onLoadSuccess={({ numPages: total }) => setNumPages(total)}
          loading={<Spinner label="Carregando PDF…" className="p-6" />}
          error={<Alert tone="error">Não foi possível carregar o PDF.</Alert>}
        >
          <div className="relative mx-auto w-fit shadow">
            <Page
              pageNumber={page}
              width={Math.max(containerWidth - 16, 240)}
              renderAnnotationLayer={false}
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
