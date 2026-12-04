import { Link } from 'react-router-dom'

import {
  ContractAnalysisAction,
  ContractAnalysisStatus,
  useAnalyses,
  type AnalysisSummary,
} from '@/features/analysis'
import { ContractTable, useContracts } from '@/features/contracts'
import { getErrorMessage } from '@/shared/lib/errors'
import { Alert } from '@/shared/ui/alert'
import { Card } from '@/shared/ui/card'
import { Spinner } from '@/shared/ui/spinner'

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
  const contracts = useContracts()
  const analyses = useAnalyses()

  if (contracts.isPending || analyses.isPending) return <Spinner />
  if (contracts.isError || analyses.isError) {
    return (
      <Alert tone="error" title="Não foi possível carregar os contratos">
        {getErrorMessage(contracts.error ?? analyses.error)}
      </Alert>
    )
  }

  const latestByContract = indexLatestAnalysisByContract(analyses.data)

  return (
    <div className="mx-auto max-w-5xl">
      <Card>
        {contracts.data.length === 0 ? (
          <div className="flex flex-col items-center gap-3 p-10 text-center">
            <p className="font-medium">Você ainda não enviou nenhum contrato.</p>
            <Link
              to="/enviar"
              className="inline-flex h-10 items-center rounded-lg bg-brand-600 px-4 text-sm font-medium text-white hover:bg-brand-700"
            >
              Enviar contrato
            </Link>
          </div>
        ) : (
          <ContractTable
            contracts={contracts.data}
            renderStatus={(contract) => (
              <ContractAnalysisStatus latest={latestByContract.get(contract.id)} />
            )}
            renderActions={(contract) => (
              <ContractAnalysisAction
                contractId={contract.id}
                latest={latestByContract.get(contract.id)}
              />
            )}
          />
        )}
      </Card>
    </div>
  )
}
