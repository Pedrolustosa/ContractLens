import { Alert } from '@/shared/ui/alert'
import { Card } from '@/shared/ui/card'
import { Spinner } from '@/shared/ui/spinner'

import type { Analysis } from '../types'

export function AnalysisProgress({ analysis }: { analysis: Analysis }) {
  if (analysis.status === 'failed') {
    return (
      <Alert tone="error" title="Could not complete the analysis">
        {analysis.error ?? 'Try uploading the contract again.'}
      </Alert>
    )
  }
  return (
    <Card className="flex flex-col items-center gap-3 p-10 text-center">
      <Spinner
        label={
          analysis.status === 'pending'
            ? 'Queued…'
            : 'Reading the contract and classifying risks…'
        }
      />
      <p className="max-w-md text-sm text-fg-muted">
        This may take a few moments. You can leave this screen and come back later — processing
        continues in the background.
      </p>
    </Card>
  )
}
