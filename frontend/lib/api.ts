import type { HealthReport, LabParameter } from '@/lib/mock-data'
import { createClient } from '@/lib/supabase/client'

const LOCAL_AUTH = process.env.NEXT_PUBLIC_AUTH_MODE !== 'supabase'
const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL
  || (process.env.NODE_ENV === 'development' ? 'http://localhost:8000' : '')

function apiUrl(path: string) {
  if (!API_BASE_URL) {
    throw new Error('The HealthLens backend URL is not configured for this deployment.')
  }
  return `${API_BASE_URL.replace(/\/+$/, '')}${path}`
}

type UploadResponse = {
  reportId: string
  filename: string
  fileType: string
  fileSize: number
  uploadedAt: string
  status: 'Pending'
}

type ReportResponse = {
  id: string
  title: string
  category: string
  date: string
  status: 'Pending' | 'Processing' | 'Analysed' | 'Failed'
  parameters: LabParameter[]
  observations: NonNullable<HealthReport['observations']>
  warnings: string[]
  reviewFlags: string[]
  history: HealthReport['history']
  pagesProcessed: number
}

type ReportSummary = {
  id: string
  title: string
  category: string
  date: string
  status: HealthReport['status']
  parameterCount: number
  attention: number
}

export type Account = {
  id: string
  email: string
  fullName: string
}

type AuthResponse = { user: Account }

export async function createAccount(fullName: string, email: string, password: string): Promise<Account> {
  const response = await fetch(apiUrl('/api/auth/signup'), {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    credentials: 'include',
    body: JSON.stringify({ fullName, email, password }),
  })
  if (!response.ok) throw await responseError(response)
  return (await response.json() as AuthResponse).user
}

export async function signIn(email: string, password: string): Promise<Account> {
  const response = await fetch(apiUrl('/api/auth/login'), {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    credentials: 'include',
    body: JSON.stringify({ email, password }),
  })
  if (!response.ok) throw await responseError(response)
  return (await response.json() as AuthResponse).user
}

export async function getCurrentAccount(): Promise<Account> {
  if (!LOCAL_AUTH) {
    const supabase = createClient()
    if (!supabase) throw new Error('Account authentication is not configured.')
    const { data, error } = await supabase.auth.getUser()
    if (error) throw new Error(error.message)
    if (!data.user) throw new Error('Sign in to continue.')
    const name = data.user.user_metadata?.full_name || data.user.user_metadata?.name
    return {
      id: data.user.id,
      email: data.user.email || '',
      fullName: typeof name === 'string' ? name : data.user.email?.split('@')[0] || 'HealthLens user',
    }
  }
  const response = await fetch(apiUrl('/api/auth/me'), {
    credentials: 'include',
    cache: 'no-store',
  })
  if (!response.ok) throw await responseError(response)
  return (await response.json() as AuthResponse).user
}

export async function signOut(): Promise<void> {
  if (!LOCAL_AUTH) {
    const supabase = createClient()
    if (!supabase) throw new Error('Account authentication is not configured.')
    const { error } = await supabase.auth.signOut()
    if (error) throw new Error(error.message)
    return
  }
  const response = await fetch(apiUrl('/api/auth/logout'), {
    method: 'POST',
    credentials: 'include',
  })
  if (!response.ok) throw await responseError(response)
}

function toHealthReport(report: ReportResponse | ReportSummary): HealthReport {
  const fullReport = report as ReportResponse
  const parameters = fullReport.parameters || []
  return {
    id: report.id,
    name: report.title,
    category: report.category,
    uploadedAt: new Date(report.date).toLocaleDateString(),
    status: report.status,
    attention: 'attention' in report
      ? report.attention
      : parameters.filter((parameter) => parameter.status === 'High' || parameter.status === 'Low').length,
    parameters,
    history: fullReport.history || {},
    observations: fullReport.observations || [],
    warnings: fullReport.warnings || [],
    reviewFlags: fullReport.reviewFlags || [],
    pagesProcessed: fullReport.pagesProcessed || 0,
  }
}

async function responseError(response: Response) {
  const body = await response.json().catch(() => null) as { detail?: string } | null
  return new Error(body?.detail || `HealthLens API request failed (${response.status}).`)
}

async function authHeaders(): Promise<Record<string, string>> {
  if (LOCAL_AUTH) return {}
  const supabase = createClient()
  if (!supabase) {
    throw new Error('Account authentication is not configured.')
  }
  const { data, error } = await supabase.auth.getSession()
  if (error) throw new Error(`Could not read the account session: ${error.message}`)
  if (!data.session?.access_token) throw new Error('Sign in before uploading or viewing reports.')
  return { Authorization: `Bearer ${data.session.access_token}` }
}

export async function uploadReport(
  file: File,
  onProgress: (progress: number) => void,
  consent: boolean,
): Promise<UploadResponse> {
  const headers = await authHeaders()
  return new Promise((resolve, reject) => {
    const request = new XMLHttpRequest()
    request.open('POST', apiUrl('/api/reports/upload'))
    request.withCredentials = true
    if (headers.Authorization) request.setRequestHeader('Authorization', headers.Authorization)
    request.upload.onprogress = (event) => {
      if (event.lengthComputable) onProgress(Math.round((event.loaded / event.total) * 100))
    }
    request.onerror = () => reject(new Error('Could not reach the HealthLens backend. Check that it is running.'))
    request.onload = () => {
      let body: UploadResponse & { detail?: string }
      try {
        body = JSON.parse(request.responseText) as UploadResponse & { detail?: string }
      } catch {
        reject(new Error('The backend returned an unreadable response.'))
        return
      }
      if (request.status < 200 || request.status >= 300) {
        reject(new Error(body.detail || `Upload failed (${request.status}).`))
        return
      }
      resolve(body)
    }
    const data = new FormData()
    data.append('file', file)
    data.append('consent', String(consent))
    request.send(data)
  })
}

export async function analyzeReport(reportId: string): Promise<HealthReport> {
  const response = await fetch(apiUrl(`/api/reports/${encodeURIComponent(reportId)}/analyze`), {
    method: 'POST',
    headers: await authHeaders(),
    credentials: 'include',
  })
  if (!response.ok) throw await responseError(response)
  return toHealthReport(await response.json() as ReportResponse)
}

export async function fetchReport(reportId: string): Promise<HealthReport> {
  const response = await fetch(apiUrl(`/api/reports/${encodeURIComponent(reportId)}`), {
    headers: await authHeaders(),
    credentials: 'include',
    cache: 'no-store',
  })
  if (!response.ok) throw await responseError(response)
  return toHealthReport(await response.json() as ReportResponse)
}

export async function fetchReports(): Promise<HealthReport[]> {
  const response = await fetch(apiUrl('/api/reports'), {
    headers: await authHeaders(),
    credentials: 'include',
    cache: 'no-store',
  })
  if (!response.ok) throw await responseError(response)
  return (await response.json() as ReportSummary[]).map(toHealthReport)
}

export async function deleteReport(reportId: string): Promise<void> {
  const response = await fetch(apiUrl(`/api/reports/${encodeURIComponent(reportId)}`), {
    method: 'DELETE',
    headers: await authHeaders(),
    credentials: 'include',
  })
  if (!response.ok) throw await responseError(response)
}
