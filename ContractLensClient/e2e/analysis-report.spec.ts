import { expect, test, type Page } from '@playwright/test'

const ANALYSIS_ID = '22222222-2222-4222-8222-222222222222'
const CONTRACT_ID = '11111111-1111-4111-8111-111111111111'

const analysis = {
  id: ANALYSIS_ID,
  contract_id: CONTRACT_ID,
  status: 'completed',
  contract_type: 'financing',
  contract_type_label: 'Financing',
  summary: 'Summary',
  clauses: [],
  figures: [],
  error: null,
  disclaimer: 'Reading aid only.',
  created_at: '2026-12-01T12:05:00Z',
  updated_at: '2026-12-01T12:06:00Z',
}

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

async function mockApi(page: Page) {
  await page.route('**/api/v1/**', async (route) => {
    const url = route.request().url()
    const method = route.request().method()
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
    if (url.includes(`/api/v1/analyses/${ANALYSIS_ID}/report`) && method === 'GET') {
      return route.fulfill({
        status: 200,
        headers: {
          'content-type': 'application/pdf',
          'content-disposition': 'attachment; filename="relatorio-financing.pdf"',
        },
        body: Buffer.from('%PDF-1.4 e2e-report'),
      })
    }
    if (url.includes(`/api/v1/analyses/${ANALYSIS_ID}`) && method === 'GET') {
      return route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify(analysis),
      })
    }
    if (url.includes(`/api/v1/contracts/${CONTRACT_ID}/file`)) {
      return route.fulfill({
        status: 200,
        contentType: 'application/pdf',
        body: Buffer.from('%PDF-1.4 mock'),
      })
    }
    if (url.includes(`/api/v1/contracts/${CONTRACT_ID}`)) {
      return route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify(contract),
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

test('downloads the analysis PDF report with the expected filename', async ({ page }) => {
  await mockApi(page)
  await seedAuth(page)
  await page.goto(`/analyses/${ANALYSIS_ID}`)
  const downloadPromise = page.waitForEvent('download')
  await page.getByRole('button', { name: /baixar relatório \(pdf\)/i }).click()
  const download = await downloadPromise
  expect(download.suggestedFilename()).toBe('relatorio-financing.pdf')
})
