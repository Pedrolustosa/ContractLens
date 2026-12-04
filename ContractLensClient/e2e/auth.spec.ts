import { expect, test, type Page } from '@playwright/test'

async function mockAuthApi(page: Page) {
  await page.route('**/api/v1/**', async (route) => {
    const url = route.request().url()
    const method = route.request().method()
    if (url.includes('/api/v1/auth/register') && method === 'POST') {
      return route.fulfill({
        status: 201,
        contentType: 'application/json',
        body: JSON.stringify({
          id: '22222222-2222-2222-2222-222222222222',
          email: 'new@example.com',
          created_at: '2026-01-01T00:00:00Z',
        }),
      })
    }
    if (url.includes('/api/v1/auth/login') && method === 'POST') {
      return route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({
          access_token: 'auth-e2e-token',
          token_type: 'bearer',
          expires_in: 3600,
          user: {
            id: '22222222-2222-2222-2222-222222222222',
            email: 'new@example.com',
            created_at: '2026-01-01T00:00:00Z',
          },
        }),
      })
    }
    if (url.includes('/api/v1/auth/me')) {
      return route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({
          id: '22222222-2222-2222-2222-222222222222',
          email: 'new@example.com',
          created_at: '2026-01-01T00:00:00Z',
        }),
      })
    }
    return route.fulfill({ status: 200, contentType: 'application/json', body: '[]' })
  })
}

test('register, open dashboard, and sign out', async ({ page }) => {
  await mockAuthApi(page)
  await page.goto('/cadastrar')
  await page.getByLabel(/^email$/i).fill('new@example.com')
  await page.getByLabel(/^password$/i).fill('Password1')
  await page.getByLabel(/confirm password/i).fill('Password1')
  await page.getByRole('button', { name: /create account/i }).click()
  await expect(page).toHaveURL(/\/$/)
  await expect(page.getByRole('heading', { name: 'Dashboard' })).toBeVisible()
  await page.getByRole('button', { name: /user menu/i }).click()
  await page.getByRole('menuitem', { name: /sign out/i }).click()
  await expect(page).toHaveURL(/\/entrar$/)
})
