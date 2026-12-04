import { z } from 'zod'

import { parseDecimal } from '@/shared/lib/format'

import type { Financing, FinancingRequest, SourceFigure } from '../types'

const required = (label: string) =>
  z
    .string()
    .trim()
    .min(1, `Enter ${label}.`)
    .refine((value) => !Number.isNaN(parseDecimal(value)), 'Invalid number.')

const optional = z
  .string()
  .trim()
  .refine((value) => value === '' || !Number.isNaN(parseDecimal(value)), 'Invalid number.')

export const financingFormSchema = z
  .object({
    principal: required('the financed amount').refine(
      (v) => parseDecimal(v) > 0,
      'Must be greater than zero.',
    ),
    annualRate: required('the annual rate').refine((v) => {
      const n = parseDecimal(v)
      return n >= 0 && n <= 200
    }, 'Use a value between 0 and 200.'),
    rateKind: z.enum(['nominal', 'effective']),
    termMonths: required('the term').refine((v) => {
      const n = parseDecimal(v)
      return Number.isInteger(n) && n >= 1 && n <= 600
    }, 'Use an integer between 1 and 600.'),
    system: z.enum(['price', 'sac']),
    monthlyFee: optional,
    upfrontFees: optional,
    declaredInstallment: optional,
    declaredCet: optional,
    extras: z.array(z.object({ month: z.string().trim(), amount: z.string().trim() })),
    confirmed: z.boolean().refine((value) => value, 'Confirm that you reviewed the figures.'),
  })
  .superRefine((values, ctx) => {
    const term = parseDecimal(values.termMonths)
    values.extras.forEach((extra, index) => {
      const month = parseDecimal(extra.month)
      if (!Number.isInteger(month) || month < 1 || month > term) {
        ctx.addIssue({
          code: 'custom',
          path: ['extras', index, 'month'],
          message: 'Month must be within the term.',
        })
      }
      if (!(parseDecimal(extra.amount) > 0)) {
        ctx.addIssue({
          code: 'custom',
          path: ['extras', index, 'amount'],
          message: 'Positive amount.',
        })
      }
    })
  })

export type FinancingFormValues = z.infer<typeof financingFormSchema>

const num = (value: string): number => parseDecimal(value)
const orZero = (value: string): number => (value === '' ? 0 : parseDecimal(value))
const orUndefined = (value: string): number | undefined =>
  value === '' ? undefined : parseDecimal(value)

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
      extras: saved.extra_amortizations.map((extra) => ({
        month: text(extra.month),
        amount: text(extra.amount),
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
