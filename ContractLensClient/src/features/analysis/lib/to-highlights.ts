import type { Clause, Highlight } from '../types'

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
