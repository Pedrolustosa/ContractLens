export class ApiError extends Error {
  readonly code: string
  readonly status: number

  constructor(code: string, message: string, status: number) {
    super(message)
    this.name = 'ApiError'
    this.code = code
    this.status = status
  }

  /** Converte o payload de erro da API (`{ error: { code, message } }`) em ApiError. */
  static async fromResponse(response: Response): Promise<ApiError> {
    try {
      const body: unknown = await response.clone().json()
      if (typeof body === 'object' && body !== null) {
        const error = (body as { error?: { code?: string; message?: string } }).error
        if (error?.message)
          return new ApiError(error.code ?? 'error', error.message, response.status)
        if (response.status === 422) {
          return new ApiError('validation_error', 'Os dados enviados são inválidos.', 422)
        }
      }
    } catch {
      // corpo não era JSON
    }
    return new ApiError('http_error', `Erro inesperado (${response.status}).`, response.status)
  }
}

export function getErrorMessage(error: unknown): string {
  if (error instanceof ApiError) return error.message
  if (error instanceof Error) return error.message
  return 'Ocorreu um erro inesperado.'
}
