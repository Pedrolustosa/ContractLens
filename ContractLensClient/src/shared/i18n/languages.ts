export const LOCALES = ['en', 'pt'] as const

export type Locale = (typeof LOCALES)[number]

export const LOCALE_STORAGE_KEY = 'contractlens-locale'

export const LOCALE_META: Record<
  Locale,
  { labelKey: 'language.en' | 'language.pt'; flag: string }
> = {
  en: { labelKey: 'language.en', flag: 'us' },
  pt: { labelKey: 'language.pt', flag: 'br' },
}

export function isLocale(value: string | null | undefined): value is Locale {
  return value === 'en' || value === 'pt'
}

export function detectLocale(): Locale {
  if (typeof window !== 'undefined') {
    const stored = window.localStorage.getItem(LOCALE_STORAGE_KEY)
    if (isLocale(stored)) return stored
    const browser = window.navigator.language.toLowerCase()
    if (browser.startsWith('pt')) return 'pt'
  }
  return 'en'
}
