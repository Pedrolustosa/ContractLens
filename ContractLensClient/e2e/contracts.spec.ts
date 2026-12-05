import { expect, test, type Page } from '@playwright/test'

const CONTRACT_ID = '11111111-1111-4111-8111-111111111111'
const ANALYSIS_ID = '22222222-2222-4222-8222-222222222222'

const contract = {
  id: CONTRACT_ID,
  filename: 'financing.pdf',
  size_bytes: 120_000,
  page_count: 2,
  pages: [
    { page: 1, width: 595, height: 842 },
    { page: 2, width: 595, height: 842 },
  ],
  created_at: '2026-12-01T12:00:00Z',
}

const analysisSummary = {
  id: ANALYSIS_ID,
  contract_id: CONTRACT_ID,
  status: 'completed',
  contract_type: 'financing',
  clause_count: 3,
  high_risk_count: 1,
  created_at: '2026-12-01T12:05:00Z',
}

async function mockContractsApi(page: Page) {
  let deleted = false

  await page.route('**/api/v1/**', async (route) => {
    const request = route.request()
    const url = request.url()
    const method = request.method()

    if (url.includes('/api/v1/auth/me')) {
      return route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({
          id: '11111111-1111-1111-1111-111111111111',
          email: 'user@example.com',
          created_at: '2026-01-01T00:00:00Z',
        }),
      })
    }

    if (url.includes('/api/v1/contracts') && method === 'GET' && !url.includes('/contracts/')) {
      const search = new URL(url).searchParams.get('search')?.toLowerCase() ?? ''
      const items =
        deleted || (search && !contract.filename.toLowerCase().includes(search)) ? [] : [contract]
      return route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({
          items,
          total: items.length,
          page: 1,
          page_size: 10,
        }),
      })
    }

    if (url.includes(`/api/v1/contracts/${CONTRACT_ID}`) && method === 'DELETE') {
      deleted = true
      return route.fulfill({ status: 204, body: '' })
    }

    if (url.includes('/api/v1/analyses') && method === 'GET' && !url.includes('/analyses/')) {
      return route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({
          items: deleted ? [] : [analysisSummary],
          total: deleted ? 0 : 1,
          page: 1,
          page_size: 50,
        }),
      })
    }

    return route.fulfill({
      status: 200,
      contentType: 'application/json',
      body: JSON.stringify({ items: [], total: 0, page: 1, page_size: 10 }),
    })
  })
}

async function seedAuth(page: Page) {
  await page.addInitScript(() => {
    localStorage.setItem(
      'contractlens-session',
      JSON.stringify({
        state: {
          token: 'e2e-token',
          expiresAt: Date.now() + 60 * 60 * 1000,
          user: { id: '11111111-1111-1111-1111-111111111111', email: 'user@example.com' },
        },
        version: 0,
      }),
    )
  })
}

test.beforeEach(async ({ page }) => {
  await mockContractsApi(page)
  await seedAuth(page)
})

test('lists contracts, searches, and deletes with confirmation', async ({ page }) => {
  await page.goto('/contracts')
  await expect(page.getByRole('heading', { name: 'Contracts' })).toBeVisible()
  await expect(page.getByText('financing.pdf')).toBeVisible()

  await page.getByLabel(/search contracts/i).fill('missing')
  await expect(page.getByText(/no contracts found for this search/i)).toBeVisible({
    timeout: 5000,
  })

  await page.getByRole('button', { name: /clear search/i }).click()
  await expect(page.getByText('financing.pdf')).toBeVisible()

  await page.getByRole('button', { name: /delete contract/i }).click()
  const dialog = page.getByRole('dialog')
  await expect(dialog).toContainText(/cannot be undone/i)
  await dialog.getByRole('button', { name: /^delete contract$/i }).click()

  await expect(page.getByText('financing.pdf')).toHaveCount(0)
  await expect(page.getByText(/have not uploaded any contracts/i)).toBeVisible()
})
