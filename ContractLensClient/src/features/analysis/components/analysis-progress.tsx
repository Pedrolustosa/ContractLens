import { Alert } from '@/shared/ui/alert'
import { Card } from '@/shared/ui/card'
import { Spinner } from '@/shared/ui/spinner'

import type { Analysis } from '../types'

/** Estado do job em background: acompanha pending/running e mostra falhas com clareza. */
export function AnalysisProgress({ analysis }: { analysis: Analysis }) {
  if (analysis.status === 'failed') {
    return (
      <Alert tone="error" title="Não foi possível concluir a análise">
        {analysis.error ?? 'Tente enviar o contrato novamente.'}
      </Alert>
    )
  }
  return (
    <Card className="flex flex-col items-center gap-3 p-10 text-center">
      <Spinner
        label={
          analysis.status === 'pending'
            ? 'Análise na fila…'
            : 'Lendo o contrato e classificando os riscos…'
        }
      />
      <p className="max-w-md text-sm text-fg-muted">
        Isso pode levar alguns instantes. Você pode sair desta tela e voltar depois: o processamento
        continua em segundo plano.
      </p>
    </Card>
  )
}
