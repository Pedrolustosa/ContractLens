import { useTranslation } from 'react-i18next'

import { cn } from '@/shared/lib/cn'

import { setLocale } from './index'
import { isLocale, LOCALES, LOCALE_META } from './languages'

export function LanguageSelect({ className }: { className?: string }) {
  const { t, i18n } = useTranslation()
  const current = isLocale(i18n.language) ? i18n.language : 'en'
  const flag = LOCALE_META[current].flag

  return (
    <label
      className={cn(
        'inline-flex h-10 items-center gap-2 rounded-lg border border-border bg-surface-raised px-2.5 text-sm shadow-xs',
        className,
      )}
    >
      <span className={cn('fi fis rounded-sm text-base leading-none', `fi-${flag}`)} aria-hidden />
      <span className="sr-only">{t('language.label')}</span>
      <select
        className="cursor-pointer bg-transparent py-1 pr-1 text-sm text-fg outline-none"
        aria-label={t('language.label')}
        value={current}
        onChange={(event) => {
          const next = event.target.value
          if (isLocale(next)) void setLocale(next)
        }}
      >
        {LOCALES.map((locale) => (
          <option key={locale} value={locale}>
            {t(LOCALE_META[locale].labelKey)}
          </option>
        ))}
      </select>
    </label>
  )
}
