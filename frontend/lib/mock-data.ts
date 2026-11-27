export type ParameterStatus = 'Normal' | 'High' | 'Low' | 'Unavailable'

export type LabParameter = {
  name: string
  value: string | null
  numericValue: number | null
  unit: string | null
  unitSource?: 'report' | 'existing_configuration' | 'unavailable'
  range: string | null
  status: ParameterStatus
  rangeSource?: 'report' | 'unavailable'
  classificationSource?: 'report_reference_interval' | 'unavailable'
  sourcePage?: number | null
}

export type HealthReport = {
  id: string
  name: string
  category: string
  uploadedAt: string
  status: 'Analysed' | 'Processing' | 'Pending' | 'Failed'
  attention: number
  parameters: LabParameter[]
  history: Record<string, { date: string; value: number }[]>
  observations?: { parameter: string; message: string; source: string }[]
  warnings?: string[]
  reviewFlags?: string[]
  pagesProcessed?: number
}

export function getStatusTone(status: ParameterStatus) {
  return status === 'Normal' ? 'normal' : status === 'High' ? 'high' : status === 'Low' ? 'low' : 'unavailable'
}

export function formatFileSize(bytes: number) {
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`
}
