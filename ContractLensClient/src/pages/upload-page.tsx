import { useState } from 'react'
import { useTranslation } from 'react-i18next'
import { useNavigate } from 'react-router-dom'

import { useStartAnalysis } from '@/features/analysis'
import { UploadDropzone, useCreateContract } from '@/features/contracts'
import { getErrorMessage } from '@/shared/lib/errors'
import { Alert } from '@/shared/ui/alert'
import { Card, CardBody, CardHeader } from '@/shared/ui/card'
import { Spinner } from '@/shared/ui/spinner'

export function UploadPage() {
  const { t } = useTranslation()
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
        <CardHeader title={t('upload.title')} description={t('upload.description')} />
        <CardBody>
          <UploadDropzone onFile={(file) => void handleFile(file)} disabled={busy} error={error} />
          {createContract.isPending && (
            <Spinner label={t('upload.uploading')} className="mt-4" />
          )}
          {startAnalysis.isPending && <Spinner label={t('upload.starting')} className="mt-4" />}
        </CardBody>
      </Card>
      <Alert tone="info" title={t('upload.beforeTitle')}>
        {t('upload.beforeBody')}
      </Alert>
    </div>
  )
}
