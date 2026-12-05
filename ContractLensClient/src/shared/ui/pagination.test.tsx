import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it, vi } from 'vitest'

import { Pagination } from './pagination'

const labels = {
  previous: 'Previous page',
  next: 'Next page',
  pageOf: (page: number, totalPages: number) => `Page ${page} of ${totalPages}`,
  totalItems: (total: number) => `${total} items`,
}

describe('Pagination', () => {
  it('exposes navigation labels and disables edges on the first page', async () => {
    const onPageChange = vi.fn()
    const user = userEvent.setup()

    render(
      <Pagination page={1} pageSize={10} total={25} onPageChange={onPageChange} labels={labels} />,
    )

    expect(screen.getByRole('navigation', { name: 'pagination' })).toBeInTheDocument()
    expect(screen.getByText('25 items')).toBeInTheDocument()
    expect(screen.getByText('Page 1 of 3')).toBeInTheDocument()

    const previous = screen.getByRole('button', { name: 'Previous page' })
    const next = screen.getByRole('button', { name: 'Next page' })
    expect(previous).toBeDisabled()
    expect(next).toBeEnabled()

    await user.click(next)
    expect(onPageChange).toHaveBeenCalledWith(2)
  })

  it('disables next on the last page and goes back', async () => {
    const onPageChange = vi.fn()
    const user = userEvent.setup()

    render(
      <Pagination page={3} pageSize={10} total={25} onPageChange={onPageChange} labels={labels} />,
    )

    expect(screen.getByRole('button', { name: 'Next page' })).toBeDisabled()
    await user.click(screen.getByRole('button', { name: 'Previous page' }))
    expect(onPageChange).toHaveBeenCalledWith(2)
  })
})
