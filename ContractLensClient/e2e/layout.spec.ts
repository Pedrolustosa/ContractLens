import { expect, test, type Page } from '@playwright/test'

async function mockApi(page: Page) {
  await page.route('**/api/v1/**', (route) =>
    route.fulfill({ status: 200, contentType: 'application/json', body: '[]' }),
  )
}

test.beforeEach(async ({ page }) => {
  await mockApi(page)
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
