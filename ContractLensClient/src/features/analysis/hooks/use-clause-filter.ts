import { useMemo } from 'react'
import { useSearchParams } from 'react-router-dom'

import { parseRiskFilter, type RiskFilter } from '../schemas/risk-filter.schema'
import type { Clause } from '../types'

/** Filtro por risco guardado na URL (`?risco=alto`), compartilhável e sem estado duplicado. */
export function useClauseFilter(clauses: Clause[]) {
  const [params, setParams] = useSearchParams()
  const filter = parseRiskFilter(params.get('risco'))

  const setFilter = (next: RiskFilter) => {
    setParams(
      (current) => {
        const updated = new URLSearchParams(current)
        if (next === 'all') updated.delete('risco')
        else updated.set('risco', next)
        return updated
      },
      { replace: true },
    )
  }

  const counts = useMemo(
    () => ({
      all: clauses.length,
      high: clauses.filter((c) => c.risk === 'high').length,
      medium: clauses.filter((c) => c.risk === 'medium').length,
      low: clauses.filter((c) => c.risk === 'low').length,
    }),
    [clauses],
  )

  const visible = useMemo(
    () => (filter === 'all' ? clauses : clauses.filter((c) => c.risk === filter)),
    [clauses, filter],
  )

  return { filter, setFilter, counts, visible }
}
