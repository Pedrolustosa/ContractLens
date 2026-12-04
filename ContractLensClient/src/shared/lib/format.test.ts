import { formatBytes, formatCurrency, formatPercent, parseDecimal } from './format'

describe('format', () => {
  it('formata moeda e percentual em pt-BR', () => {
    expect(formatCurrency(300000)).toBe('R$ 300.000,00')
    expect(formatPercent(9.5)).toBe('9,50%')
  })

  it('formata tamanho de arquivo', () => {
    expect(formatBytes(512)).toBe('512 B')
    expect(formatBytes(2048)).toBe('2 KB')
    expect(formatBytes(3 * 1024 * 1024)).toBe('3.0 MB')
  })

  it.each([
    ['300.000,00', 300000],
    ['R$ 2.900,50', 2900.5],
    ['9,5', 9.5],
    ['300000.50', 300000.5],
    ['240', 240],
  ])('interpreta "%s" como %d', (input, expected) => {
    expect(parseDecimal(input)).toBe(expected)
  })

  it.each(['', 'abc', '1,2,3', '12a'])('rejeita "%s"', (input) => {
    expect(parseDecimal(input)).toBeNaN()
  })
})
