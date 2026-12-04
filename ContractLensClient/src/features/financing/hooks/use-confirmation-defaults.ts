import { useMemo } from 'react'

import { buildDefaults, type FinancingFormValues } from '../schemas/financing.schema'
import type { Financing, SourceFigure } from '../types'

export function useConfirmationDefaults(
  figures: SourceFigure[],
  saved: Financing['inputs'] | undefined,
): FinancingFormValues {
  return useMemo(() => buildDefaults(figures, saved), [figures, saved])
}
