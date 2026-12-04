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
      await navigate(`/analyses/${analysis.id}`)
    } catch (caught) {
      setError(getErrorMessage(caught))
    }
  }

  return (
    <div className="mx-auto flex max-w-3xl flex-col gap-6">
      <Card>
        <CardHeader
          title="Upload a contract for analysis"
          description="Rental, services, or financing. We detect the type, extract key clauses, and classify risk."
        />
        <div className="p-4">
          <UploadDropzone onFile={(file) => void handleFile(file)} disabled={busy} error={error} />
          {createContract.isPending && (
            <Spinner label="Uploading and reading the PDF…" className="mt-4" />
          )}
          {startAnalysis.isPending && (
            <Spinner label="Starting analysis…" className="mt-4" />
          )}
        </div>
      </Card>
      <Alert tone="info" title="Before you upload">
        We only accept PDFs with selectable text. If your contract is a photo or a scanned document,
        run OCR first. Critical figures always require your confirmation before any calculation.
      </Alert>
    </div>
  )
}
