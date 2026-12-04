import i18n from '@/shared/i18n'

export class ApiError extends Error {
  readonly code: string
  readonly status: number

  constructor(code: string, message: string, status: number) {
    super(message)
    this.name = 'ApiError'
    this.code = code
    this.status = status
  }

  static async fromResponse(response: Response): Promise<ApiError> {
    try {
      const body: unknown = await response.clone().json()
      if (typeof body === 'object' && body !== null) {
        const error = (body as { error?: { code?: string; message?: string } }).error
        if (error?.message)
          return new ApiError(error.code ?? 'error', error.message, response.status)
        if (response.status === 422) {
          return new ApiError('validation_error', i18n.t('errors.validation'), 422)
        }
      }
    } catch (parseError: unknown) {
      void parseError
    }
    return new ApiError(
      'http_error',
      i18n.t('errors.unexpectedHttp', { status: response.status }),
      response.status,
    )
  }
}

export function getErrorMessage(error: unknown): string {
  if (error instanceof ApiError) return error.message
  if (error instanceof Error) return error.message
  return i18n.t('common.unexpectedError')
}
