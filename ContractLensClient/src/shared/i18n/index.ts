import i18n from 'i18next'
import { initReactI18next } from 'react-i18next'

import { detectLocale, LOCALE_STORAGE_KEY, type Locale } from './languages'
import en from './locales/en.json'
import pt from './locales/pt.json'

void i18n.use(initReactI18next).init({
  resources: {
    en: { translation: en },
    pt: { translation: pt },
  },
  lng: detectLocale(),
  fallbackLng: 'en',
  interpolation: { escapeValue: false },
})

if (typeof document !== 'undefined') {
  document.documentElement.lang = i18n.language
}

i18n.on('languageChanged', (lng) => {
  if (typeof document !== 'undefined') document.documentElement.lang = lng
  if (typeof window !== 'undefined' && (lng === 'en' || lng === 'pt')) {
    window.localStorage.setItem(LOCALE_STORAGE_KEY, lng)
  }
})

export async function setLocale(locale: Locale): Promise<void> {
  await i18n.changeLanguage(locale)
}

export { i18n }
export default i18n
