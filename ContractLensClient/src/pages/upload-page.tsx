import { useState } from 'react'
import { useNavigate } from 'react-router-dom'

import { useStartAnalysis } from '@/features/analysis'
import { UploadDropzone, useCreateContract } from '@/features/contracts'
import { getErrorMessage } from '@/shared/lib/errors'
import { Alert } from '@/shared/ui/alert'
import { Card, CardHeader } from '@/shared/ui/card'
import { Spinner } from '@/shared/ui/spinner'

export function UploadPage() {
  const navigate = useNavigate()
  const createContract = useCreateContract()
  const startAnalysis = useStartAnalysis()
  const [error, setError] = useState<string | null>(null)

  const busy = createContract.isPending || startAnalysis.isPending

  const handleFile = async (file: File) => {
    setError(null)
    try {
      const contract = await createContract.mutateAsync(file)
      const analysis = await startAnalysis.mutateAsync(contract.id)
      await navigate(`/analises/${analysis.id}`)
    } catch (caught) {
      setError(getErrorMessage(caught))
    }
  }

  return (
    <div className="mx-auto flex max-w-3xl flex-col gap-6">
      <Card>
        <CardHeader
          title="Envie o contrato para análise"
          description="Aluguel, prestação de serviços ou financiamento. Identificamos o tipo, extraímos as cláusulas-chave e classificamos o risco."
        />
        <div className="p-4">
          <UploadDropzone onFile={(file) => void handleFile(file)} disabled={busy} error={error} />
          {createContract.isPending && <Spinner label="Enviando e lendo o PDF…" className="mt-4" />}
          {startAnalysis.isPending && <Spinner label="Iniciando a análise…" className="mt-4" />}
        </div>
      </Card>
      <Alert tone="info" title="Antes de enviar">
        Aceitamos apenas PDFs com texto selecionável. Se o seu contrato é uma foto ou um documento
        escaneado, aplique OCR antes de enviar. Seus números críticos sempre passam pela sua
        confirmação antes de qualquer cálculo.
      </Alert>
    </div>
  )
}
