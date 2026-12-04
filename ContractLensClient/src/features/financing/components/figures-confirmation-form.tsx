import { zodResolver } from '@hookform/resolvers/zod'
import { Plus, Trash2 } from 'lucide-react'
import { useFieldArray, useForm, type UseFormRegister } from 'react-hook-form'
import { useTranslation } from 'react-i18next'

import { Alert } from '@/shared/ui/alert'
import { Button } from '@/shared/ui/button'
import { Card, CardHeader } from '@/shared/ui/card'
import { Input, Select } from '@/shared/ui/input'

import {
  createFinancingFormSchema,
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

function SourceTrace({ figures, keys }: { figures: SourceFigure[]; keys: string[] }) {
  const { t } = useTranslation()
  const found = figures.filter((figure) => keys.includes(figure.key))
  if (found.length === 0) {
    return (
      <p className="rounded-lg border border-dashed border-border-subtle p-3 text-xs text-fg-muted">
        {t('financing.missingFigure')}
      </p>
    )
  }
  return (
    <div className="flex flex-col gap-2">
      {found.map((figure) => (
        <figure key={figure.key} className="rounded-lg bg-surface-muted p-3 text-xs">
          <figcaption className="mb-1 font-medium text-fg-muted">
            {figure.page
              ? t('financing.originalExcerptPage', { page: figure.page })
              : t('financing.originalExcerpt')}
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

export function FiguresConfirmationForm(props: FiguresConfirmationFormProps) {
  const { i18n } = useTranslation()
  return <FiguresConfirmationFormInner key={i18n.language} {...props} />
}

function FiguresConfirmationFormInner({
  figures,
  defaultValues,
  isSubmitting,
  onSubmit,
}: FiguresConfirmationFormProps) {
  const { t } = useTranslation()
  const {
    register,
    control,
    handleSubmit,
    formState: { errors },
  } = useForm<FinancingFormValues>({
    resolver: zodResolver(createFinancingFormSchema()),
    defaultValues,
  })
  const extras = useFieldArray({ control, name: 'extras' })
  const typedRegister: UseFormRegister<FinancingFormValues> = register

  return (
    <form
      onSubmit={(event) => void handleSubmit((values) => onSubmit(toRequest(values)))(event)}
      noValidate
      aria-label={t('financing.formLabel')}
    >
      <Card>
        <CardHeader title={t('financing.formTitle')} description={t('financing.formDescription')} />
        <Row trace={<SourceTrace figures={figures} keys={['principal']} />}>
          <Input
            label={t('financing.principal')}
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
            label={t('financing.annualRate')}
            inputMode="decimal"
            error={errors.annualRate?.message}
            {...typedRegister('annualRate')}
          />
          <Select label={t('financing.rateKind')} {...typedRegister('rateKind')}>
            <option value="nominal">{t('financing.rateNominal')}</option>
            <option value="effective">{t('financing.rateEffective')}</option>
          </Select>
        </Row>
        <Row trace={<SourceTrace figures={figures} keys={['term_months']} />}>
          <Input
            label={t('financing.termMonths')}
            inputMode="numeric"
            error={errors.termMonths?.message}
            {...typedRegister('termMonths')}
          />
        </Row>
        <Row trace={<SourceTrace figures={figures} keys={['amortization_system']} />}>
          <Select label={t('financing.system')} {...typedRegister('system')}>
            <option value="sac">{t('financing.systemSac')}</option>
            <option value="price">{t('financing.systemPrice')}</option>
          </Select>
        </Row>
        <Row trace={<SourceTrace figures={figures} keys={['installment']} />}>
          <Input
            label={t('financing.declaredInstallment')}
            inputMode="decimal"
            hint={t('financing.declaredInstallmentHint')}
            error={errors.declaredInstallment?.message}
            {...typedRegister('declaredInstallment')}
          />
        </Row>
        <Row trace={<SourceTrace figures={figures} keys={['cet_annual']} />}>
          <Input
            label={t('financing.declaredCet')}
            inputMode="decimal"
            error={errors.declaredCet?.message}
            {...typedRegister('declaredCet')}
          />
        </Row>
        <Row
          trace={
            <p className="rounded-lg bg-surface-muted p-3 text-xs text-fg-muted">
              {t('financing.feesHint')}
            </p>
          }
        >
          <Input
            label={t('financing.monthlyFee')}
            inputMode="decimal"
            error={errors.monthlyFee?.message}
            {...typedRegister('monthlyFee')}
          />
          <Input
            label={t('financing.upfrontFees')}
            inputMode="decimal"
            error={errors.upfrontFees?.message}
            {...typedRegister('upfrontFees')}
          />
        </Row>
        <div className="flex flex-col gap-3 p-4">
          <div className="flex items-center justify-between">
            <h3 className="text-sm font-semibold">{t('financing.extrasTitle')}</h3>
            <Button
              variant="secondary"
              size="sm"
              onClick={() => extras.append({ month: '', amount: '' })}
            >
              <Plus className="size-4" aria-hidden /> {t('financing.add')}
            </Button>
          </div>
          {extras.fields.map((field, index) => (
            <div key={field.id} className="grid grid-cols-[1fr_1fr_auto] items-end gap-3">
              <Input
                label={t('financing.extraMonth', { index: index + 1 })}
                inputMode="numeric"
                error={errors.extras?.[index]?.month?.message}
                {...typedRegister(`extras.${index}.month`)}
              />
              <Input
                label={t('financing.extraAmount', { index: index + 1 })}
                inputMode="decimal"
                error={errors.extras?.[index]?.amount?.message}
                {...typedRegister(`extras.${index}.amount`)}
              />
              <Button
                variant="ghost"
                size="icon"
                aria-label={t('financing.removeExtra', { index: index + 1 })}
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
            <span>{t('financing.confirmCheckbox')}</span>
          </label>
          {errors.confirmed && <Alert tone="error">{errors.confirmed.message}</Alert>}
          <div>
            <Button type="submit" isLoading={isSubmitting}>
              {t('financing.submit')}
            </Button>
          </div>
        </div>
      </Card>
    </form>
  )
}
