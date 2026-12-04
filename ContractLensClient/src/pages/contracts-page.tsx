import { Search, Upload } from 'lucide-react'
import { useRef, useState } from 'react'
import { useTranslation } from 'react-i18next'
import { Link, useNavigate, useSearchParams } from 'react-router-dom'

import {
  ContractAnalysisAction,
  ContractAnalysisStatus,
  useStartAnalysis,
  useAnalyses,
  type AnalysisSummary,
} from '@/features/analysis'
import {
  ContractTable,
  contractSortSchema,
  useContracts,
  useDeleteContract,
} from '@/features/contracts'
import { getErrorMessage } from '@/shared/lib/errors'
import { Alert } from '@/shared/ui/alert'
import { linkButtonClassName } from '@/shared/ui/button-styles'
import { Card, CardHeader } from '@/shared/ui/card'
import { ConfirmDialog } from '@/shared/ui/confirm-dialog'
import { EmptyState } from '@/shared/ui/empty-state'
import { Input, Pagination, Select } from '@/shared/ui'
import { Skeleton } from '@/shared/ui/skeleton'

function indexLatestAnalysisByContract(analyses: AnalysisSummary[]) {
  const latestByContract = new Map<string, AnalysisSummary>()
  for (const analysis of analyses) {
    if (!latestByContract.has(analysis.contract_id)) {
      latestByContract.set(analysis.contract_id, analysis)
    }
  }
  return latestByContract
}

export function ContractsPage() {
  const { t } = useTranslation()
  const navigate = useNavigate()
  const [searchParams, setSearchParams] = useSearchParams()
  const search = searchParams.get('busca') ?? ''
  const sortRaw = searchParams.get('ordem') ?? 'created_at_desc'
  const sortParsed = contractSortSchema.safeParse(sortRaw)
  const sort = sortParsed.success ? sortParsed.data : 'created_at_desc'
  const pageRaw = Number(searchParams.get('pagina') ?? '1')
  const page = Number.isFinite(pageRaw) && pageRaw > 0 ? Math.floor(pageRaw) : 1

  const [searchInput, setSearchInput] = useState(search)
  const [confirmDeleteId, setConfirmDeleteId] = useState<string | null>(null)
  const [liveMessage, setLiveMessage] = useState('')
  const debounceRef = useRef<number | null>(null)

  const contracts = useContracts({ search, sort, page, page_size: 10 })
  const contractIds = contracts.data?.items.map((contract) => contract.id) ?? []
  const analyses = useAnalyses({
    contract_ids: contractIds.length > 0 ? contractIds : undefined,
    page: 1,
    page_size: 50,
  })
  const removeContract = useDeleteContract()
  const startAnalysis = useStartAnalysis()

  const setParamState = (next: { busca?: string; ordem?: string; pagina?: number }) => {
    const params = new URLSearchParams(searchParams)
    if (next.busca !== undefined) {
      if (next.busca.trim()) params.set('busca', next.busca.trim())
      else params.delete('busca')
    }
    if (next.ordem !== undefined) {
      if (next.ordem === 'created_at_desc') params.delete('ordem')
      else params.set('ordem', next.ordem)
    }
    if (next.pagina !== undefined) {
      if (next.pagina <= 1) params.delete('pagina')
      else params.set('pagina', String(next.pagina))
    }
    setSearchParams(params, { replace: true })
  }

  if (contracts.isPending || analyses.isPending) {
    return (
      <div className="mx-auto max-w-5xl">
        <Skeleton className="h-72" />
      </div>
    )
  }
  if (contracts.isError || analyses.isError) {
    return (
      <Alert tone="error" title={t('contracts.loadError')}>
        {getErrorMessage(contracts.error ?? analyses.error)}
      </Alert>
    )
  }

  const latestByContract = indexLatestAnalysisByContract(analyses.data.items)
  const items = contracts.data.items
  const hasSearch = search.trim().length > 0
  const showEmpty = contracts.data.total === 0 && !hasSearch
  const showNoResults = contracts.data.total === 0 && hasSearch

  return (
    <div className="mx-auto max-w-5xl">
      <Card>
        <CardHeader
          title={t('contracts.title')}
          description={t('contracts.description')}
          action={
            <Link to="/upload" className={linkButtonClassName('primary', 'sm')}>
              <Upload className="size-4" aria-hidden />
              {t('nav.upload')}
            </Link>
          }
        />
        <div className="border-b border-border px-4 py-4 lg:px-6">
          <div className="flex flex-wrap items-center gap-3">
            <div className="relative min-w-64 flex-1">
              <Search
                className="pointer-events-none absolute top-1/2 left-3 size-4 -translate-y-1/2 text-fg-muted"
                aria-hidden
              />
              <Input
                label={t('contracts.searchLabel')}
                value={searchInput}
                onChange={(event) => {
                  const value = event.currentTarget.value
                  setSearchInput(value)
                  if (debounceRef.current) window.clearTimeout(debounceRef.current)
                  debounceRef.current = window.setTimeout(() => {
                    setParamState({ busca: value, pagina: 1 })
                  }, 350)
                }}
                placeholder={t('contracts.searchPlaceholder')}
                className="pl-9"
              />
            </div>
            <Select
              label={t('contracts.sortLabel')}
              value={sort}
              onChange={(event) =>
                setParamState({ ordem: event.currentTarget.value, pagina: 1 })
              }
              className="min-w-52"
            >
              <option value="created_at_desc">{t('contracts.sortNewest')}</option>
              <option value="created_at_asc">{t('contracts.sortOldest')}</option>
              <option value="filename_asc">{t('contracts.sortFileAsc')}</option>
              <option value="filename_desc">{t('contracts.sortFileDesc')}</option>
            </Select>
          </div>
        </div>
        {showEmpty ? (
          <EmptyState
            icon={Search}
            title={t('contracts.empty')}
            action={
              <Link to="/upload" className={linkButtonClassName('primary', 'md')}>
                {t('nav.upload')}
              </Link>
            }
          />
        ) : showNoResults ? (
          <div className="space-y-3 p-6 text-sm">
            <p className="text-fg-muted">{t('contracts.noResults')}</p>
            <button
              type="button"
              className={linkButtonClassName('secondary', 'sm')}
              onClick={() => {
                setSearchInput('')
                setParamState({ busca: '', pagina: 1 })
              }}
            >
              {t('contracts.clearSearch')}
            </button>
          </div>
        ) : (
          <div>
            <ContractTable
              contracts={items}
              renderStatus={(contract) => (
                <ContractAnalysisStatus latest={latestByContract.get(contract.id)} />
              )}
              renderActions={(contract) => (
                <ContractAnalysisAction
                  contractId={contract.id}
                  latest={latestByContract.get(contract.id)}
                  onView={(analysisId) => void navigate(`/analyses/${analysisId}`)}
                  onReanalyze={(id) =>
                    startAnalysis.mutate(id, {
                      onSuccess: (analysis) => {
                        setLiveMessage(t('contracts.reanalyzeSuccess'))
                        void navigate(`/analyses/${analysis.id}`)
                      },
                    })
                  }
                  onDelete={(id) => setConfirmDeleteId(id)}
                  isReanalyzing={startAnalysis.isPending}
                  isDeleting={removeContract.isPending && confirmDeleteId === contract.id}
                  reanalyzeError={
                    startAnalysis.isError ? getErrorMessage(startAnalysis.error) : null
                  }
                  deleteError={removeContract.isError ? getErrorMessage(removeContract.error) : null}
                />
              )}
            />
            <div className="border-t border-border px-4 py-3 lg:px-6">
              <Pagination
                page={page}
                pageSize={contracts.data.page_size}
                total={contracts.data.total}
                onPageChange={(next) => setParamState({ pagina: next })}
                labels={{
                  previous: t('contracts.prevPage'),
                  next: t('contracts.nextPage'),
                  pageOf: (current, totalPages) =>
                    t('contracts.pageOf', { page: current, total: totalPages }),
                  totalItems: (total) => t('contracts.totalItems', { total }),
                }}
              />
            </div>
          </div>
        )}
      </Card>
      <ConfirmDialog
        open={Boolean(confirmDeleteId)}
        onOpenChange={(open) => {
          if (!open) setConfirmDeleteId(null)
        }}
        title={t('contracts.deleteTitle')}
        description={t('contracts.deleteConfirm')}
        confirmLabel={t('contracts.delete')}
        cancelLabel={t('common.cancel')}
        isConfirming={removeContract.isPending}
        onConfirm={() => {
          if (!confirmDeleteId) return
          removeContract.mutate(confirmDeleteId, {
            onSuccess: () => {
              if (items.length === 1 && page > 1) setParamState({ pagina: page - 1 })
              setConfirmDeleteId(null)
              setLiveMessage(t('contracts.deleteSuccess'))
            },
          })
        }}
      />
      <p className="sr-only" aria-live="polite">
        {liveMessage}
      </p>
    </div>
  )
}
