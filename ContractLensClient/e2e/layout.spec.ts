import { expect, test, type Page } from '@playwright/test'

async function mockApi(page: Page) {
  await page.route('**/api/v1/**', async (route) => {
    const url = route.request().url()
    if (url.includes('/api/v1/auth/login')) {
      return route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({
          access_token: 'e2e-token',
          token_type: 'bearer',
          expires_in: 3600,
          user: {
            id: '11111111-1111-1111-1111-111111111111',
            email: 'user@example.com',
            created_at: '2026-01-01T00:00:00Z',
          },
        }),
      })
    }
    if (url.includes('/api/v1/auth/register')) {
      return route.fulfill({
        status: 201,
        contentType: 'application/json',
        body: JSON.stringify({
          id: '11111111-1111-1111-1111-111111111111',
          email: 'user@example.com',
          created_at: '2026-01-01T00:00:00Z',
        }),
      })
    }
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
    return route.fulfill({ status: 200, contentType: 'application/json', body: '[]' })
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
  await mockApi(page)
  await seedAuth(page)
  await page.goto('/')
})

test('shows the fixed legal disclaimer and navigation', async ({ page }) => {
  await expect(page.getByRole('note')).toContainText('does not replace')
  const sidebar = page.getByTestId('sidebar')
  await expect(sidebar.getByRole('link', { name: 'Contracts' })).toBeVisible()
  await sidebar.getByRole('link', { name: 'Upload contract' }).click()
  await expect(page).toHaveURL(/\/upload$/)
})

test('collapses and expands the sidebar', async ({ page }) => {
  const sidebar = page.getByTestId('sidebar')
  await expect(sidebar).toHaveAttribute('data-collapsed', 'false')

  await page.getByRole('button', { name: 'Collapse sidebar' }).click()
  await expect(sidebar).toHaveAttribute('data-collapsed', 'true')

  await page.getByRole('button', { name: 'Expand sidebar' }).click()
  await expect(sidebar).toHaveAttribute('data-collapsed', 'false')
})

test('toggles theme and keeps the choice after reload', async ({ page }) => {
  const html = page.locator('html')
  await page.getByRole('button', { name: 'Enable dark theme' }).click()
  await expect(html).toHaveClass(/dark/)

  await page.reload()
  await expect(html).toHaveClass(/dark/)

  await page.getByRole('button', { name: 'Enable light theme' }).click()
  await expect(html).not.toHaveClass(/dark/)
})

test.describe('mobile', () => {
  test.use({ viewport: { width: 390, height: 800 } })

  test('opens the sidebar as a drawer and closes it with Esc', async ({ page }) => {
    await expect(page.getByTestId('sidebar')).toBeHidden()

    await page.getByRole('button', { name: 'Open menu' }).click()
    const drawer = page.getByRole('dialog')
    await expect(drawer.getByRole('link', { name: 'Contracts' })).toBeVisible()

    await page.keyboard.press('Escape')
    await expect(drawer).toBeHidden()
  })
})
