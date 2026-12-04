import { zodResolver } from '@hookform/resolvers/zod'
import { Plus, Trash2 } from 'lucide-react'
import { useFieldArray, useForm, type UseFormRegister } from 'react-hook-form'

import { Alert } from '@/shared/ui/alert'
import { Button } from '@/shared/ui/button'
import { Card, CardHeader } from '@/shared/ui/card'
import { Input, Select } from '@/shared/ui/input'

import {
  financingFormSchema,
  toRequest,
  type FinancingFormValues,
} from '../schemas/financing.schema'
import type { FinancingRequest, SourceFigure } from '../types'

interface FiguresConfirmationFormProps {
  figures: SourceFigure[]
  defaultValues: FinancingFormValues
  isSubmitting: boolean
  onSubmit: (request: FinancingRequest) => void
}

/** Mostra, ao lado do campo, o trecho original do contrato de onde o número foi extraído. */
function SourceTrace({ figures, keys }: { figures: SourceFigure[]; keys: string[] }) {
  const found = figures.filter((figure) => keys.includes(figure.key))
  if (found.length === 0) {
    return (
      <p className="rounded-lg border border-dashed border-border-subtle p-3 text-xs text-fg-muted">
        Não encontramos este número no contrato. Preencha manualmente se ele constar do documento.
      </p>
    )
  }
  return (
    <div className="flex flex-col gap-2">
      {found.map((figure) => (
        <figure key={figure.key} className="rounded-lg bg-surface-muted p-3 text-xs">
          <figcaption className="mb-1 font-medium text-fg-muted">
            Trecho original{figure.page ? ` (página ${figure.page})` : ''}
          </figcaption>
          <blockquote className="italic">{figure.quote}</blockquote>
        </figure>
      ))}
    </div>
  )
}

function Row({ children, trace }: { children: React.ReactNode; trace: React.ReactNode }) {
  return (
    <div className="grid gap-4 border-b border-border-subtle p-4 last:border-b-0 md:grid-cols-2">
      <div className="flex flex-col gap-3">{children}</div>
      {trace}
    </div>
  )
}

export function FiguresConfirmationForm({
  figures,
  defaultValues,
  isSubmitting,
  onSubmit,
}: FiguresConfirmationFormProps) {
  const {
    register,
    control,
    handleSubmit,
    formState: { errors },
  } = useForm<FinancingFormValues>({
    resolver: zodResolver(financingFormSchema),
    defaultValues,
  })
  const extras = useFieldArray({ control, name: 'extras' })
  const typedRegister: UseFormRegister<FinancingFormValues> = register

  return (
    <form
      onSubmit={(event) => void handleSubmit((values) => onSubmit(toRequest(values)))(event)}
      noValidate
      aria-label="Confirmação dos números do financiamento"
    >
      <Card>
        <CardHeader
          title="Confirme os números do contrato"
          description="Confira cada valor ao lado do trecho original e corrija o que for preciso antes de calcular."
        />
        <Row trace={<SourceTrace figures={figures} keys={['principal']} />}>
          <Input
            label="Valor financiado (R$)"
            inputMode="decimal"
            error={errors.principal?.message}
            {...typedRegister('principal')}
          />
        </Row>
        <Row
          trace={
            <SourceTrace
              figures={figures}
              keys={['nominal_rate_annual', 'effective_rate_annual']}
            />
          }
        >
          <Input
            label="Taxa de juros anual (%)"
            inputMode="decimal"
            error={errors.annualRate?.message}
            {...typedRegister('annualRate')}
          />
          <Select label="Tipo da taxa" {...typedRegister('rateKind')}>
            <option value="nominal">Nominal (mensal = taxa ÷ 12)</option>
            <option value="effective">Efetiva (mensal = raiz 12ª)</option>
          </Select>
        </Row>
        <Row trace={<SourceTrace figures={figures} keys={['term_months']} />}>
          <Input
            label="Prazo (meses)"
            inputMode="numeric"
            error={errors.termMonths?.message}
            {...typedRegister('termMonths')}
          />
        </Row>
        <Row trace={<SourceTrace figures={figures} keys={['amortization_system']} />}>
          <Select label="Sistema de amortização" {...typedRegister('system')}>
            <option value="sac">SAC (amortização constante)</option>
            <option value="price">Price (parcelas fixas)</option>
          </Select>
        </Row>
        <Row trace={<SourceTrace figures={figures} keys={['installment']} />}>
          <Input
            label="Primeira parcela declarada (R$)"
            inputMode="decimal"
            hint="Usada para comparar com o valor recalculado."
            error={errors.declaredInstallment?.message}
            {...typedRegister('declaredInstallment')}
          />
        </Row>
        <Row trace={<SourceTrace figures={figures} keys={['cet_annual']} />}>
          <Input
            label="CET anual declarado (%)"
            inputMode="decimal"
            error={errors.declaredCet?.message}
            {...typedRegister('declaredCet')}
          />
        </Row>
        <Row
          trace={
            <p className="rounded-lg bg-surface-muted p-3 text-xs text-fg-muted">
              Seguros e tarifas entram no CET e na parcela. Informe os valores que constam do
              contrato (se houver).
            </p>
          }
        >
          <Input
            label="Seguros e tarifas mensais (R$)"
            inputMode="decimal"
            error={errors.monthlyFee?.message}
            {...typedRegister('monthlyFee')}
          />
          <Input
            label="Tarifas na contratação (R$)"
            inputMode="decimal"
            error={errors.upfrontFees?.message}
            {...typedRegister('upfrontFees')}
          />
        </Row>
        <div className="flex flex-col gap-3 p-4">
          <div className="flex items-center justify-between">
            <h3 className="text-sm font-semibold">Amortizações extras (opcional)</h3>
            <Button
              variant="secondary"
              size="sm"
              onClick={() => extras.append({ month: '', amount: '' })}
            >
              <Plus className="size-4" aria-hidden /> Adicionar
            </Button>
          </div>
          {extras.fields.map((field, index) => (
            <div key={field.id} className="grid grid-cols-[1fr_1fr_auto] items-end gap-3">
              <Input
                label={`Mês da amortização ${index + 1}`}
                inputMode="numeric"
                error={errors.extras?.[index]?.month?.message}
                {...typedRegister(`extras.${index}.month`)}
              />
              <Input
                label={`Valor da amortização ${index + 1} (R$)`}
                inputMode="decimal"
                error={errors.extras?.[index]?.amount?.message}
                {...typedRegister(`extras.${index}.amount`)}
              />
              <Button
                variant="ghost"
                size="icon"
                aria-label={`Remover amortização ${index + 1}`}
                onClick={() => extras.remove(index)}
              >
                <Trash2 className="size-4" aria-hidden />
              </Button>
            </div>
          ))}
        </div>
        <div className="flex flex-col gap-3 border-t border-border-subtle p-4">
          <label className="flex items-start gap-2 text-sm">
            <input type="checkbox" className="mt-0.5 size-4" {...typedRegister('confirmed')} />
            <span>
              Revisei os números acima em relação ao contrato e confirmo que estão corretos.
            </span>
          </label>
          {errors.confirmed && <Alert tone="error">{errors.confirmed.message}</Alert>}
          <div>
            <Button type="submit" isLoading={isSubmitting}>
              Confirmar e calcular
            </Button>
          </div>
        </div>
      </Card>
    </form>
  )
}
