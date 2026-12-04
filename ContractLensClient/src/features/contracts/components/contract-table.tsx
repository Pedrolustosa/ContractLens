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
      <table className="w-full min-w-[40rem] text-left text-sm">
        <caption className="sr-only">{t('contracts.caption')}</caption>
        <thead className="border-b border-border-subtle text-xs text-fg-muted uppercase">
          <tr>
            <th scope="col" className="px-4 py-3 font-medium">
              {t('contracts.file')}
            </th>
            <th scope="col" className="px-4 py-3 font-medium">
              {t('contracts.pages')}
            </th>
            <th scope="col" className="px-4 py-3 font-medium">
              {t('contracts.size')}
            </th>
            <th scope="col" className="px-4 py-3 font-medium">
              {t('contracts.uploaded')}
            </th>
            {renderStatus && (
              <th scope="col" className="px-4 py-3 font-medium">
                {t('contracts.analysis')}
              </th>
            )}
            {renderActions && (
              <th scope="col" className="px-4 py-3 text-right font-medium">
                {t('contracts.actions')}
              </th>
            )}
          </tr>
        </thead>
        <tbody className="divide-y divide-border-subtle">
          {contracts.map((contract) => (
            <tr key={contract.id}>
              <td className="px-4 py-3">
                <span className="flex items-center gap-2 font-medium">
                  <FileText className="size-4 shrink-0 text-brand-600" aria-hidden />
                  <span className="truncate">{contract.filename}</span>
                </span>
              </td>
              <td className="px-4 py-3">{contract.page_count}</td>
              <td className="px-4 py-3">{formatBytes(contract.size_bytes)}</td>
              <td className="px-4 py-3 whitespace-nowrap">{formatDate(contract.created_at)}</td>
              {renderStatus && <td className="px-4 py-3">{renderStatus(contract)}</td>}
              {renderActions && <td className="px-4 py-3 text-right">{renderActions(contract)}</td>}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
