import { useTranslation } from 'react-i18next'

import { cn } from '@/shared/lib/cn'

import { riskLabel } from '../labels'
import type { RiskFilter } from '../schemas/risk-filter.schema'
import type { Clause } from '../types'
import { RiskBadge } from './risk-badge'

interface ClauseListProps {
  clauses: Clause[]
  filter: RiskFilter
  counts: Record<RiskFilter, number>
  selectedId: string | null
  onFilterChange: (filter: RiskFilter) => void
  onSelect: (clause: Clause) => void
}

export function ClauseList({
  clauses,
  filter,
  counts,
  selectedId,
  onFilterChange,
  onSelect,
}: ClauseListProps) {
  const { t } = useTranslation()
  const filters: { value: RiskFilter; label: string }[] = [
    { value: 'all', label: t('labels.filterAll') },
    { value: 'high', label: riskLabel(t, 'high') },
    { value: 'medium', label: riskLabel(t, 'medium') },
    { value: 'low', label: riskLabel(t, 'low') },
  ]

  return (
    <div className="flex flex-col gap-3">
      <div role="group" aria-label={t('analysis.filterByRisk')} className="flex flex-wrap gap-2">
        {filters.map(({ value, label }) => (
          <button
            key={value}
            type="button"
            aria-pressed={filter === value}
            onClick={() => onFilterChange(value)}
            className={cn(
              'cursor-pointer rounded-full border px-3 py-1 text-xs font-medium transition-colors',
              filter === value
                ? 'border-brand-600 bg-brand-600 text-white'
                : 'border-border-subtle text-fg-muted hover:bg-surface-muted',
            )}
          >
            {label} ({counts[value]})
          </button>
        ))}
      </div>

      {clauses.length === 0 ? (
        <p className="py-6 text-center text-sm text-fg-muted">{t('analysis.noClauses')}</p>
      ) : (
        <ul className="flex flex-col gap-3">
          {clauses.map((clause) => {
            const page = clause.evidences[0]?.page
            const selected = clause.id === selectedId
            return (
              <li key={clause.id}>
                <button
                  type="button"
                  aria-pressed={selected}
                  onClick={() => onSelect(clause)}
                  className={cn(
                    'flex w-full cursor-pointer flex-col gap-2 rounded-lg border p-3 text-left transition-colors',
                    selected
                      ? 'border-brand-500 bg-brand-50 dark:bg-brand-950'
                      : 'border-border-subtle hover:bg-surface-muted',
                  )}
                >
                  <span className="flex flex-wrap items-center justify-between gap-2">
                    <span className="font-semibold">{clause.title}</span>
                    <span className="flex items-center gap-2">
                      {page !== undefined && (
                        <span className="text-xs text-fg-muted">
                          {t('analysis.pageAbbr', { page })}
                        </span>
                      )}
                      <RiskBadge risk={clause.risk} />
                    </span>
                  </span>
                  <span className="text-sm">{clause.plain_summary}</span>
                  <span className="text-xs text-fg-muted">{clause.risk_reason}</span>
                  <blockquote className="border-l-2 border-border-subtle pl-3 text-xs text-fg-muted italic">
                    {clause.quote}
                  </blockquote>
                </button>
              </li>
            )
          })}
        </ul>
      )}
    </div>
  )
}
