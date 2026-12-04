import '@testing-library/jest-dom/vitest'
import '@/shared/i18n'

import { cleanup } from '@testing-library/react'
import { File as NodeFile } from 'node:buffer'
import { FormData as NodeFormData } from 'undici'
import { afterAll, afterEach, beforeAll, beforeEach } from 'vitest'

import i18n from '@/shared/i18n'

import { server } from './mocks/server'

globalThis.ResizeObserver ??= class {
  observe() {}
  unobserve() {}
  disconnect() {}
}
globalThis.matchMedia ??= ((query: string) => ({
  matches: false,
  media: query,
  addEventListener: () => {},
  removeEventListener: () => {},
  addListener: () => {},
  removeListener: () => {},
  onchange: null,
  dispatchEvent: () => false,
})) as typeof matchMedia

class TestFormData extends NodeFormData {
  override append(name: string, value: unknown, filename?: string): void {
    if (typeof value === 'object' && value !== null && 'name' in value && 'type' in value) {
      const file = value as { name: string; type: string }
      super.append(name, new NodeFile(['content'], filename ?? file.name, { type: file.type }))
    } else {
      super.append(name, String(value))
    }
  }
}
globalThis.FormData = TestFormData as unknown as typeof FormData

beforeAll(() => server.listen({ onUnhandledFrame: 'error' }))
beforeEach(async () => {
  await i18n.changeLanguage('en')
})
afterEach(() => {
  cleanup()
  server.resetHandlers()
  localStorage.clear()
  document.documentElement.classList.remove('dark')
})
afterAll(() => server.close())
