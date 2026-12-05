import { ApiError } from '@/shared/lib/errors'
import { apiUrl, authHeaders } from '@/shared/lib/http'

export interface DownloadedReport {
  blob: Blob
  filename: string
}

function filenameFromDisposition(header: string | null): string {
  if (!header) return 'relatorio.pdf'
  const utfMatch = /filename\*=UTF-8''([^;]+)/i.exec(header)
  if (utfMatch?.[1]) return decodeURIComponent(utfMatch[1]).replace(/["']/g, '')
  const plainMatch = /filename="?([^";]+)"?/i.exec(header)
  if (plainMatch?.[1]) return plainMatch[1].trim()
  return 'relatorio.pdf'
}

export async function downloadAnalysisReport(analysisId: string): Promise<DownloadedReport> {
  const response = await fetch(apiUrl(`/api/v1/analyses/${analysisId}/report`), {
    headers: authHeaders(),
  })
  if (!response.ok) throw await ApiError.fromResponse(response)
  return {
    blob: await response.blob(),
    filename: filenameFromDisposition(response.headers.get('Content-Disposition')),
  }
}
