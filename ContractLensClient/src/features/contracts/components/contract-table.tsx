import { FileText } from 'lucide-react'
import type { ReactNode } from 'react'

import { formatBytes, formatDate } from '@/shared/lib/format'

import type { Contract } from '../types'

interface ContractTableProps {
  contracts: Contract[]
  /** Ações por linha, fornecidas pela página (composição entre features). */
  renderActions?: (contract: Contract) => ReactNode
  renderStatus?: (contract: Contract) => ReactNode
}

export function ContractTable({ contracts, renderActions, renderStatus }: ContractTableProps) {
  return (
    <div className="overflow-x-auto">
      <table className="w-full min-w-[40rem] text-left text-sm">
        <caption className="sr-only">Contratos enviados</caption>
        <thead className="border-b border-border-subtle text-xs text-fg-muted uppercase">
          <tr>
            <th scope="col" className="px-4 py-3 font-medium">
              Arquivo
            </th>
            <th scope="col" className="px-4 py-3 font-medium">
              Páginas
            </th>
            <th scope="col" className="px-4 py-3 font-medium">
              Tamanho
            </th>
            <th scope="col" className="px-4 py-3 font-medium">
              Enviado em
            </th>
            {renderStatus && (
              <th scope="col" className="px-4 py-3 font-medium">
                Análise
              </th>
            )}
            {renderActions && (
              <th scope="col" className="px-4 py-3 text-right font-medium">
                Ações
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
