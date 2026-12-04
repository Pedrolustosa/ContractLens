import { z } from 'zod'

import { parseDecimal } from '@/shared/lib/format'

import type { Financing, FinancingRequest, SourceFigure } from '../types'

const required = (label: string) =>
  z
    .string()
    .trim()
    .min(1, `Informe ${label}.`)
    .refine((value) => !Number.isNaN(parseDecimal(value)), 'Número inválido.')

const optional = z
  .string()
  .trim()
  .refine((value) => value === '' || !Number.isNaN(parseDecimal(value)), 'Número inválido.')

export const financingFormSchema = z
  .object({
    principal: required('o valor financiado').refine(
      (v) => parseDecimal(v) > 0,
      'Deve ser maior que zero.',
    ),
    annualRate: required('a taxa anual').refine((v) => {
      const n = parseDecimal(v)
      return n >= 0 && n <= 200
    }, 'Use um valor entre 0 e 200.'),
    rateKind: z.enum(['nominal', 'effective']),
    termMonths: required('o prazo').refine((v) => {
      const n = parseDecimal(v)
      return Number.isInteger(n) && n >= 1 && n <= 600
    }, 'Use um número inteiro entre 1 e 600.'),
    system: z.enum(['price', 'sac']),
    monthlyFee: optional,
    upfrontFees: optional,
    declaredInstallment: optional,
    declaredCet: optional,
    extras: z.array(z.object({ month: z.string().trim(), amount: z.string().trim() })),
    confirmed: z.boolean().refine((value) => value, 'Confirme que revisou os números.'),
  })
  .superRefine((values, ctx) => {
    const term = parseDecimal(values.termMonths)
    values.extras.forEach((extra, index) => {
      const month = parseDecimal(extra.month)
      if (!Number.isInteger(month) || month < 1 || month > term) {
        ctx.addIssue({
          code: 'custom',
          path: ['extras', index, 'month'],
          message: 'Mês dentro do prazo.',
        })
      }
      if (!(parseDecimal(extra.amount) > 0)) {
        ctx.addIssue({
          code: 'custom',
          path: ['extras', index, 'amount'],
          message: 'Valor positivo.',
        })
      }
    })
  })

export type FinancingFormValues = z.infer<typeof financingFormSchema>

const num = (value: string): number => parseDecimal(value)
const orZero = (value: string): number => (value === '' ? 0 : parseDecimal(value))
const orUndefined = (value: string): number | undefined =>
  value === '' ? undefined : parseDecimal(value)

/** Converte o formulário (textos pt-BR) no corpo da API; `confirmed` é sempre verdadeiro aqui. */
export function toRequest(values: FinancingFormValues): FinancingRequest {
  return {
    confirmed: true,
    principal: num(values.principal),
    annual_rate_percent: num(values.annualRate),
    rate_kind: values.rateKind,
    term_months: num(values.termMonths),
    system: values.system,
    monthly_fee: orZero(values.monthlyFee),
    upfront_fees: orZero(values.upfrontFees),
    extra_amortizations: values.extras.map((extra) => ({
      month: num(extra.month),
      amount: num(extra.amount),
    })),
    declared_installment: orUndefined(values.declaredInstallment),
    declared_cet_annual_percent: orUndefined(values.declaredCet),
  }
}

const text = (value: number | null | undefined): string =>
  value === null || value === undefined ? '' : String(value)

/** Valores iniciais: o que o usuário já confirmou antes ou, senão, o que foi extraído do PDF. */
export function buildDefaults(
  figures: SourceFigure[],
  saved: Financing['inputs'] | undefined,
): FinancingFormValues {
  if (saved) {
    return {
      principal: text(saved.principal),
      annualRate: text(saved.annual_rate_percent),
      rateKind: saved.rate_kind,
      termMonths: text(saved.term_months),
      system: saved.system,
      monthlyFee: saved.monthly_fee ? text(saved.monthly_fee) : '',
      upfrontFees: saved.upfront_fees ? text(saved.upfront_fees) : '',
      declaredInstallment: text(saved.declared_installment),
      declaredCet: text(saved.declared_cet_annual_percent),
      extras: saved.extra_amortizations.map((e) => ({
        month: text(e.month),
        amount: text(e.amount),
      })),
      confirmed: false,
    }
  }
  const value = (key: string): string => figures.find((f) => f.key === key)?.value ?? ''
  const nominal = value('nominal_rate_annual')
  return {
    principal: value('principal'),
    annualRate: nominal || value('effective_rate_annual'),
    rateKind: nominal || !value('effective_rate_annual') ? 'nominal' : 'effective',
    termMonths: value('term_months'),
    system: value('amortization_system') === 'price' ? 'price' : 'sac',
    monthlyFee: '',
    upfrontFees: '',
    declaredInstallment: value('installment'),
    declaredCet: value('cet_annual'),
    extras: [],
    confirmed: false,
  }
}
