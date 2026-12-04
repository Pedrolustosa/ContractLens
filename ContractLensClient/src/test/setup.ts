import '@testing-library/jest-dom/vitest'

import { cleanup } from '@testing-library/react'
import { File as NodeFile } from 'node:buffer'
import { FormData as NodeFormData } from 'undici'
import { afterAll, afterEach, beforeAll } from 'vitest'

import { server } from './mocks/server'

// jsdom não implementa estas APIs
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

// O fetch do Node não aceita o File do jsdom em FormData: usa o FormData nativo e troca
// o arquivo por um File nativo equivalente (o conteúdo não importa para o servidor simulado).
class TestFormData extends NodeFormData {
  override append(name: string, value: unknown, filename?: string): void {
    if (typeof value === 'object' && value !== null && 'name' in value && 'type' in value) {
      const file = value as { name: string; type: string }
      super.append(name, new NodeFile(['conteudo'], filename ?? file.name, { type: file.type }))
    } else {
      super.append(name, String(value))
    }
  }
}
globalThis.FormData = TestFormData as unknown as typeof FormData

beforeAll(() => server.listen({ onUnhandledFrame: 'error' }))
afterEach(() => {
  cleanup()
  server.resetHandlers()
  localStorage.clear()
  document.documentElement.classList.remove('dark')
})
afterAll(() => server.close())
