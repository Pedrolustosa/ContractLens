import { expect, test, type Page } from '@playwright/test'

/** O e2e de layout não depende do servidor: a API é simulada na rede do navegador. */
async function mockApi(page: Page) {
  await page.route('**/api/v1/**', (route) =>
    route.fulfill({ status: 200, contentType: 'application/json', body: '[]' }),
  )
}

test.beforeEach(async ({ page }) => {
  await mockApi(page)
  await page.goto('/')
})

test('exibe o aviso legal fixo e a navegação', async ({ page }) => {
  await expect(page.getByRole('note')).toContainText('não substitui')
  const sidebar = page.getByTestId('sidebar')
  await expect(sidebar.getByRole('link', { name: 'Contratos' })).toBeVisible()
  await sidebar.getByRole('link', { name: 'Enviar contrato' }).click()
  await expect(page).toHaveURL(/\/enviar$/)
})

test('abre e fecha a sidebar', async ({ page }) => {
  const sidebar = page.getByTestId('sidebar')
  await expect(sidebar).toHaveAttribute('data-collapsed', 'false')

  await page.getByRole('button', { name: 'Recolher menu lateral' }).click()
  await expect(sidebar).toHaveAttribute('data-collapsed', 'true')

  await page.getByRole('button', { name: 'Expandir menu lateral' }).click()
  await expect(sidebar).toHaveAttribute('data-collapsed', 'false')
})

test('alterna o tema e mantém a escolha após recarregar', async ({ page }) => {
  const html = page.locator('html')
  await page.getByRole('button', { name: 'Ativar tema escuro' }).click()
  await expect(html).toHaveClass(/dark/)

  await page.reload()
  await expect(html).toHaveClass(/dark/)

  await page.getByRole('button', { name: 'Ativar tema claro' }).click()
  await expect(html).not.toHaveClass(/dark/)
})

test.describe('mobile', () => {
  test.use({ viewport: { width: 390, height: 800 } })

  test('abre a sidebar como drawer e fecha com Esc', async ({ page }) => {
    await expect(page.getByTestId('sidebar')).toBeHidden()

    await page.getByRole('button', { name: 'Abrir menu' }).click()
    const drawer = page.getByRole('dialog')
    await expect(drawer.getByRole('link', { name: 'Contratos' })).toBeVisible()

    await page.keyboard.press('Escape')
    await expect(drawer).toBeHidden()
  })
})
