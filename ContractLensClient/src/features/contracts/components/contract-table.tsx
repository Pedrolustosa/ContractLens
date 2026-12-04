import { FileText } from 'lucide-react'
import type { ReactNode } from 'react'
import { useTranslation } from 'react-i18next'

import { formatBytes, formatDate } from '@/shared/lib/format'

import type { Contract } from '../types'

interface ContractTableProps {
  contracts: Contract[]
  renderActions?: (contract: Contract) => ReactNode
  renderStatus?: (contract: Contract) => ReactNode
}

export function ContractTable({ contracts, renderActions, renderStatus }: ContractTableProps) {
  const { t } = useTranslation()
  return (
    <div className="overflow-x-auto">
      <table className="w-full min-w-160 border-separate border-spacing-0 text-left text-sm">
        <caption className="sr-only">{t('contracts.caption')}</caption>
        <thead>
          <tr className="bg-surface-muted/60 text-xs tracking-wide text-fg-muted uppercase">
            <th
              scope="col"
              className="border-b border-border px-4 py-3.5 font-medium first:rounded-tl-[inherit] lg:px-6"
            >
              {t('contracts.file')}
            </th>
            <th scope="col" className="border-b border-border px-4 py-3.5 font-medium">
              {t('contracts.uploaded')}
            </th>
            {renderStatus && (
              <th scope="col" className="border-b border-border px-4 py-3.5 font-medium">
                {t('contracts.analysis')}
              </th>
            )}
            {renderActions && (
              <th
                scope="col"
                className="border-b border-border px-4 py-3.5 text-right font-medium lg:px-6"
              >
                {t('contracts.actions')}
              </th>
            )}
          </tr>
        </thead>
        <tbody>
          {contracts.map((contract) => (
            <tr
              key={contract.id}
              className="group transition-colors duration-150 hover:bg-surface-muted/70"
            >
              <td className="border-b border-border px-4 py-4 align-middle lg:px-6">
                <div className="flex min-w-0 items-start gap-3">
                  <span className="mt-0.5 inline-flex size-9 shrink-0 items-center justify-center rounded-lg bg-brand-100 text-brand-700 dark:bg-brand-500/15 dark:text-brand-200">
                    <FileText className="size-4" aria-hidden />
                  </span>
                  <span className="min-w-0">
                    <span className="block truncate font-medium text-fg">{contract.filename}</span>
                    <span className="mt-0.5 block text-xs text-fg-muted tabular-nums">
                      {t('contracts.fileMeta', {
                        pages: contract.page_count,
                        size: formatBytes(contract.size_bytes),
                      })}
                    </span>
                  </span>
                </div>
              </td>
              <td className="border-b border-border px-4 py-4 align-middle whitespace-nowrap text-fg-muted tabular-nums">
                {formatDate(contract.created_at)}
              </td>
              {renderStatus && (
                <td className="border-b border-border px-4 py-4 align-middle">
                  {renderStatus(contract)}
                </td>
              )}
              {renderActions && (
                <td className="border-b border-border px-4 py-4 align-middle lg:px-6">
                  <div className="flex justify-end">{renderActions(contract)}</div>
                </td>
              )}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
