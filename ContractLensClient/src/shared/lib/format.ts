import { format, parseISO } from 'date-fns'
import { ptBR } from 'date-fns/locale'

const currency = new Intl.NumberFormat('pt-BR', { style: 'currency', currency: 'BRL' })
const percent = new Intl.NumberFormat('pt-BR', {
  minimumFractionDigits: 2,
  maximumFractionDigits: 2,
})

export const formatCurrency = (value: number): string => currency.format(value)

/** Recebe o número já em percentual (ex.: 9.5 -> "9,50%"). */
export const formatPercent = (value: number): string => `${percent.format(value)}%`

export function formatDate(iso: string): string {
  return format(parseISO(iso), "dd 'de' MMM 'de' yyyy, HH:mm", { locale: ptBR })
}

export function formatBytes(bytes: number): string {
  if (bytes < 1024) return `${bytes} B`
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(0)} KB`
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`
}

/** Aceita "300.000,00", "300000,5" e "300000.50". Retorna NaN se inválido. */
export function parseDecimal(input: string): number {
  const text = input.trim().replace(/[R$\s%]/g, '')
  if (text === '') return Number.NaN
  const normalized = text.includes(',') ? text.replace(/\./g, '').replace(',', '.') : text
  return /^-?\d+(\.\d+)?$/.test(normalized) ? Number(normalized) : Number.NaN
}
