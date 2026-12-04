import js from '@eslint/js'
import reactHooks from 'eslint-plugin-react-hooks'
import reactRefresh from 'eslint-plugin-react-refresh'
import globals from 'globals'
import tseslint from 'typescript-eslint'

const FEATURES = ['contracts', 'analysis', 'financing', 'auth']

const relativeParentImports = {
  group: ['../../*'],
  message: 'Use o alias "@/" em vez de caminhos relativos que sobem pastas.',
}

/** no-restricted-imports por camada: app → pages → features → shared (nunca no sentido contrário). */
const restrict = (patterns) => ({
  rules: { 'no-restricted-imports': ['error', { patterns: [relativeParentImports, ...patterns] }] },
})

export default tseslint.config(
  {
    ignores: [
      'dist',
      'coverage',
      'playwright-report',
      'test-results',
      'src/shared/lib/api/schema.d.ts',
    ],
  },
  js.configs.recommended,
  ...tseslint.configs.recommendedTypeChecked,
  {
    languageOptions: {
      globals: { ...globals.browser, ...globals.node },
      parserOptions: { projectService: true, tsconfigRootDir: import.meta.dirname },
    },
    plugins: { 'react-hooks': reactHooks, 'react-refresh': reactRefresh },
    rules: {
      ...reactHooks.configs.recommended.rules,
      'react-refresh/only-export-components': ['warn', { allowConstantExport: true }],
      '@typescript-eslint/consistent-type-imports': ['error', { fixStyle: 'inline-type-imports' }],
      '@typescript-eslint/no-misused-promises': [
        'error',
        { checksVoidReturn: { attributes: false } },
      ],
    },
  },
  {
    files: ['eslint.config.js', 'playwright.config.ts'],
    ...tseslint.configs.disableTypeChecked,
  },

  // shared não conhece features, pages nem app
  {
    files: ['src/shared/**/*.{ts,tsx}'],
    ...restrict([
      {
        group: ['@/features/*', '@/features/**'],
        message: 'shared não pode depender de features.',
      },
      { group: ['@/pages/*', '@/app/*'], message: 'shared não pode depender de pages ou app.' },
    ]),
  },
  // pages compõem features e shared, mas não importam do app
  {
    files: ['src/pages/**/*.{ts,tsx}'],
    ...restrict([{ group: ['@/app/*', '@/app/**'], message: 'pages não podem importar de app.' }]),
  },
  // uma feature nunca importa outra feature (suba para shared ou componha na página)
  ...FEATURES.map((feature) => ({
    files: [`src/features/${feature}/**/*.{ts,tsx}`],
    ...restrict([
      {
        group: ['@/app/*', '@/app/**', '@/pages/*', '@/pages/**'],
        message: 'features não importam de app/pages.',
      },
      {
        group: FEATURES.filter((other) => other !== feature).flatMap((other) => [
          `@/features/${other}`,
          `@/features/${other}/*`,
        ]),
        message:
          'Uma feature não importa de outra: suba o código para shared ou componha na página.',
      },
    ]),
  })),

  // testes e mocks podem usar qualquer camada
  {
    files: ['**/*.test.{ts,tsx}', 'src/test/**/*.{ts,tsx}', 'e2e/**/*.ts'],
    rules: {
      'no-restricted-imports': 'off',
      '@typescript-eslint/no-unsafe-assignment': 'off',
      '@typescript-eslint/no-unsafe-member-access': 'off',
      '@typescript-eslint/unbound-method': 'off',
    },
  },
)
