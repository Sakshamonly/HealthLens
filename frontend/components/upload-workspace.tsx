'use client'

import Link from 'next/link'
import { ChangeEvent, DragEvent, useEffect, useMemo, useState } from 'react'
import {
  AlertCircle,
  ArrowLeft,
  FileHeart,
  FileText,
  LoaderCircle,
  Printer,
  Search,
  Trash2,
  Upload,
  UploadCloud,
} from 'lucide-react'
import {
  Area,
  AreaChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import { analyzeReport, fetchReport, uploadReport } from '@/lib/api'
import {
  formatFileSize,
  getStatusTone,
  HealthReport,
  LabParameter,
} from '@/lib/mock-data'

const steps = [
  'Upload the report for processing',
  'Extract supported laboratory values',
  'Validate and normalize available results',
  'Prepare the report for review',
]

export function UploadWorkspace() {
  const [file, setFile] = useState<File | null>(null)
  const [verifiedType, setVerifiedType] = useState<string | null>(null)
  const [reportId, setReportId] = useState<string | null>(null)
  const [report, setReport] = useState<HealthReport | null>(null)
  const [error, setError] = useState('')
  const [uploading, setUploading] = useState(false)
  const [processing, setProcessing] = useState(false)
  const [uploadProgress, setUploadProgress] = useState(0)
  const [loadingReport, setLoadingReport] = useState(false)
  const [search, setSearch] = useState('')
  const [parameter, setParameter] = useState('')
  const [consented, setConsented] = useState(false)

  useEffect(() => {
    const id = new URLSearchParams(window.location.search).get('report')
    if (!id) return
    setLoadingReport(true)
    fetchReport(id)
      .then((result) => {
        setReport(result)
        setReportId(result.id)
        setParameter(result.parameters[0]?.name || '')
      })
      .catch((cause: Error) => setError(cause.message))
      .finally(() => setLoadingReport(false))
  }, [])

  const choose = (candidate: File | null) => {
    setError('')
    if (!candidate) return
    const extension = candidate.name.split('.').pop()?.toLowerCase()
    if (!['jpg', 'jpeg', 'png', 'pdf'].includes(extension || '')) {
      setError('Choose a JPG, PNG, or PDF laboratory report.')
      return
    }
    if (candidate.size === 0 || candidate.size > 10 * 1024 * 1024) {
      setError('The report must be greater than 0 bytes and no larger than 10 MB.')
      return
    }
    setFile(candidate)
    setVerifiedType(null)
    setReport(null)
    setReportId(null)
    setUploadProgress(0)
  }

  const removeFile = () => {
    setFile(null)
    setVerifiedType(null)
    setReport(null)
    setReportId(null)
    setUploadProgress(0)
    setError('')
  }

  const drop = (event: DragEvent<HTMLDivElement>) => {
    event.preventDefault()
    choose(event.dataTransfer.files[0] || null)
  }

  const start = async () => {
    setError('')
    if (!reportId && !consented) {
      setError('Review the privacy notice and confirm you are authorized to submit this report.')
      return
    }
    setUploading(Boolean(file && !reportId))
    setProcessing(Boolean(reportId))
    try {
      let id = reportId
      if (!id) {
        if (!file) {
          setError('Choose a report before starting analysis.')
          return
        }
        const uploaded = await uploadReport(file, setUploadProgress, consented)
        id = uploaded.reportId
        setVerifiedType(uploaded.fileType)
        setReportId(id)
        setUploading(false)
        setProcessing(true)
      }
      const result = await analyzeReport(id)
      setReport(result)
      setParameter(result.parameters[0]?.name || '')
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : 'The report could not be processed.')
    } finally {
      setUploading(false)
      setProcessing(false)
    }
  }

  const reset = () => {
    setFile(null)
    setReportId(null)
    setReport(null)
    setError('')
    setUploadProgress(0)
    window.history.replaceState(null, '', '/upload')
  }

  if (loadingReport) {
    return <LoadingState message="Loading the selected report…" />
  }
  if (report) {
    return (
      <AnalysisWorkspace
        report={report}
        search={search}
        setSearch={setSearch}
        parameter={parameter}
        setParameter={setParameter}
        onUploadAnother={reset}
      />
    )
  }

  return (
    <div className="mx-auto max-w-4xl">
      <Link href="/dashboard" className="inline-flex items-center gap-2 text-sm font-semibold text-[#3182ce]">
        <ArrowLeft className="size-4" /> Back to dashboard
      </Link>
      <div className="mt-8">
        <h1 className="font-display text-4xl font-semibold tracking-[-.07em] text-[#142d4e]">
          Upload Your Lab Report
        </h1>
        <p className="mt-3 text-sm leading-6 text-[#71879a]">
          Upload a CBC report as JPG, PNG, or PDF. The service checks the file type before processing.
        </p>
      </div>

      <div className="mt-8 grid gap-6 lg:grid-cols-[1.2fr_.8fr]">
        <section
          onDragOver={(event) => event.preventDefault()}
          onDrop={drop}
          className="rounded-3xl border border-dashed border-[#9ecfe9] bg-white p-6 text-center sm:p-10"
        >
          <div className="mx-auto grid size-16 place-items-center rounded-2xl bg-[#eaf7ff] text-[#3182ce]">
            <UploadCloud className="size-7" />
          </div>
          <h2 className="mt-6 font-display text-xl font-semibold tracking-[-.04em]">
            Drop your report here
          </h2>
          <p className="mt-2 text-sm text-[#8297aa]">JPG, PNG, or PDF · max 10 MB</p>
          <label className="mt-6 inline-flex cursor-pointer items-center gap-2 rounded-xl bg-[#3182ce] px-4 py-3 text-sm font-semibold text-white transition hover:bg-[#256eb1] focus-within:ring-2 focus-within:ring-[#142d4e]">
            <UploadCloud className="size-4" /> Browse files
            <input
              type="file"
              accept=".pdf,.png,.jpg,.jpeg"
              className="sr-only"
              onChange={(event: ChangeEvent<HTMLInputElement>) => choose(event.target.files?.[0] || null)}
            />
          </label>

          {file && (
            <div className="mx-auto mt-7 flex max-w-sm items-center justify-between rounded-xl border border-[#e2edf5] bg-[#f8fbfd] p-3 text-left">
              <div className="flex min-w-0 items-center gap-3">
                <FileText className="size-5 shrink-0 text-[#3182ce]" />
                <div className="min-w-0">
                  <p className="truncate text-xs font-semibold text-[#315675]">{file.name}</p>
                  <p className="mt-1 text-[10px] text-[#8da0b0]">
                    {verifiedType ? `Verified ${verifiedType}` : file.type || 'Type checked by backend'} · {formatFileSize(file.size)}
                  </p>
                </div>
              </div>
              <button
                type="button"
                className="text-[#a3b1bd] hover:text-[#b84f4f]"
                onClick={removeFile}
                aria-label="Remove selected report"
              >
                <Trash2 className="size-4" />
              </button>
            </div>
          )}

          {uploading && (
            <div className="mt-5 text-left" aria-live="polite">
              <div className="flex justify-between text-xs font-semibold text-[#688399]">
                <span>Uploading report</span><span>{uploadProgress}%</span>
              </div>
              <div className="mt-2 h-2 overflow-hidden rounded-full bg-[#e9f2f8]">
                <div className="h-full rounded-full bg-[#3182ce] transition-all" style={{ width: `${uploadProgress}%` }} />
              </div>
            </div>
          )}

          {error && (
            <p className="mt-5 flex items-center justify-center gap-2 text-xs font-medium text-[#b84f4f]" role="alert">
              <AlertCircle className="size-4" /> {error}
            </p>
          )}
          {!reportId && (
            <label className="mt-5 flex items-start gap-2 text-left text-xs leading-5 text-[#71879a]">
              <input
                type="checkbox"
                checked={consented}
                onChange={(event) => setConsented(event.target.checked)}
                className="mt-1 accent-[#3182ce]"
              />
              <span>
                I am authorized to submit this report and understand its file is processed by the configured HealthLens backend, while the extracted analysis is saved to my account.{' '}
                <Link href="/privacy" className="font-semibold text-[#3182ce] underline">Read the privacy notice</Link>.
              </span>
            </label>
          )}
          <button
            type="button"
            onClick={start}
            disabled={uploading || processing || (!file && !reportId) || (!reportId && !consented)}
            className="mt-7 w-full rounded-xl bg-[#142d4e] py-3.5 text-sm font-semibold text-white transition hover:bg-[#234a70] disabled:cursor-not-allowed disabled:opacity-40"
          >
            {reportId ? 'Retry analysis' : 'Analyze Report'}
          </button>
          <p className="mt-4 text-[11px] leading-5 text-[#8297aa]">
            The source file is held temporarily during processing. A successfully analyzed report is saved to your account; failed uploads can remain temporarily for retry.
          </p>
        </section>

        <aside className="rounded-3xl border border-[#e2edf5] bg-[#f3f9fd] p-6">
          <h2 className="font-display text-lg font-semibold tracking-[-.04em]">What happens next?</h2>
          <div className="mt-5 flex flex-col gap-4">
            {steps.map((step, index) => (
              <div className="flex gap-3" key={step}>
                <span className="grid size-7 shrink-0 place-items-center rounded-lg bg-white text-xs font-semibold text-[#3182ce]">
                  {index + 1}
                </span>
                <p className="pt-1 text-sm leading-5 text-[#315675]">{step}</p>
              </div>
            ))}
          </div>
        </aside>
      </div>

      {processing && (
        <div className="fixed inset-0 z-40 grid place-items-center bg-[#142d4e]/25 p-5" role="status" aria-live="polite">
          <div className="w-full max-w-md rounded-3xl bg-white p-8 text-center shadow-xl">
            <LoaderCircle className="mx-auto size-9 animate-spin text-[#3182ce]" />
            <h2 className="mt-5 font-display text-2xl font-semibold text-[#142d4e]">Analyzing your report</h2>
            <p className="mt-2 text-sm text-[#71879a]">The report analysis pipeline is processing the uploaded document.</p>
          </div>
        </div>
      )}
    </div>
  )
}

function LoadingState({ message }: { message: string }) {
  return (
    <div className="grid min-h-64 place-items-center text-sm text-[#71879a]" role="status">
      <span className="flex items-center gap-3"><LoaderCircle className="size-5 animate-spin text-[#3182ce]" />{message}</span>
    </div>
  )
}

function AnalysisWorkspace({
  report,
  search,
  setSearch,
  parameter,
  setParameter,
  onUploadAnother,
}: {
  report: HealthReport
  search: string
  setSearch: (value: string) => void
  parameter: string
  setParameter: (value: string) => void
  onUploadAnother: () => void
}) {
  const visible = useMemo(
    () => report.parameters.filter((item) => item.name.toLowerCase().includes(search.toLowerCase())),
    [report.parameters, search],
  )
  const chart = report.history[parameter] || []
  const classified = report.parameters.filter((item) => item.status !== 'Unavailable').length
  const outsideRange = report.parameters.filter((item) => item.status === 'High' || item.status === 'Low').length

  return (
    <div>
      <div className="flex flex-col justify-between gap-5 sm:flex-row sm:items-start">
        <div>
          <Link href="/dashboard" className="inline-flex items-center gap-2 text-sm font-semibold text-[#3182ce]">
            <ArrowLeft className="size-4" /> Back to dashboard
          </Link>
          <h1 className="mt-5 break-words font-display text-3xl font-semibold tracking-[-.07em] text-[#142d4e]">{report.name}</h1>
          <div className="mt-2 flex flex-wrap items-center gap-2 text-xs text-[#8297aa]">
            <span>{report.category}</span><span>·</span><span>Uploaded: {report.uploadedAt}</span>
            <span className="rounded-full bg-[#e8f8ef] px-2 py-1 font-semibold text-[#299362]">{report.status}</span>
          </div>
        </div>
        <div className="flex flex-wrap gap-2">
          <button onClick={() => window.print()} className="inline-flex items-center gap-2 rounded-xl border border-[#dfeaf2] bg-white px-3 py-2 text-xs font-semibold text-[#52718b]">
            <Printer className="size-4" /> Print
          </button>
          <button onClick={onUploadAnother} className="inline-flex items-center gap-2 rounded-xl bg-[#3182ce] px-3 py-2 text-xs font-semibold text-white">
            <Upload className="size-4" /> Upload another
          </button>
        </div>
      </div>

      <div className="mt-8 grid gap-4 sm:grid-cols-3">
        <SummaryCard label="Parameters extracted" value={report.parameters.length} />
        <SummaryCard label="With report reference range" value={classified} />
        <SummaryCard label="Outside report-provided range" value={outsideRange} warning />
      </div>

      <div className="mt-8 grid gap-6 xl:grid-cols-[1.3fr_.7fr]">
        <section className="rounded-2xl border border-[#e2edf5] bg-white p-5 sm:p-6">
          <div className="flex flex-col justify-between gap-3 sm:flex-row sm:items-center">
            <div>
              <h2 className="font-display text-xl font-semibold tracking-[-.05em]">Report trends</h2>
              <p className="mt-1 text-xs text-[#879bad]">Patient-linked history is shown only when available.</p>
            </div>
            {report.parameters.length > 0 && (
              <select value={parameter} onChange={(event) => setParameter(event.target.value)} className="rounded-lg border border-[#e0eaf2] bg-[#f9fcff] px-3 py-2 text-xs font-medium text-[#46667f]">
                {Array.from(new Set(report.parameters.map((item) => item.name))).map((name) => (
                  <option key={name} value={name}>{name}</option>
                ))}
              </select>
            )}
          </div>
          <div className="mt-5 h-64">
            {chart.length ? (
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={chart}>
                  <CartesianGrid stroke="#edf3f7" vertical={false} />
                  <XAxis dataKey="date" tickLine={false} axisLine={false} />
                  <YAxis tickLine={false} axisLine={false} />
                  <Tooltip />
                  <Area type="monotone" dataKey="value" stroke="#3182ce" fill="#dff4ff" strokeWidth={3} />
                </AreaChart>
              </ResponsiveContainer>
            ) : (
              <div className="grid h-full place-items-center rounded-xl bg-[#f8fbfe] px-5 text-center text-sm text-[#8ca0b2]">
                No earlier analyzed report in this account includes this parameter.
              </div>
            )}
          </div>
        </section>

        <section className="rounded-2xl border border-[#e2edf5] bg-white p-5 sm:p-6">
          <div className="flex items-center gap-2">
            <AlertCircle className="size-5 text-[#3182ce]" />
            <h2 className="font-display text-xl font-semibold tracking-[-.05em]">Informational observations</h2>
          </div>
          {report.observations?.length ? (
            <ul className="mt-5 space-y-4">
              {report.observations.map((observation, index) => (
                <li key={`${observation.parameter}-${index}`} className="border-b border-[#edf2f6] pb-4 text-sm leading-6 text-[#607b92] last:border-0">
                  <strong>{observation.parameter}:</strong> {observation.message}
                </li>
              ))}
            </ul>
          ) : (
            <p className="mt-5 text-sm leading-6 text-[#8297aa]">No model observations were returned for this report.</p>
          )}
        </section>
      </div>

      {report.warnings?.length ? (
        <section className="mt-6 rounded-2xl border border-[#f0e1b9] bg-[#fffaf0] p-5">
          <h2 className="font-semibold text-[#795f2d]">Important interpretation notes</h2>
          <ul className="mt-3 list-disc space-y-2 pl-5 text-xs leading-5 text-[#7c6a48]">
            {report.warnings.map((warning) => <li key={warning}>{warning}</li>)}
          </ul>
        </section>
      ) : null}
      {report.reviewFlags?.length ? (
        <section className="mt-6 rounded-2xl border border-[#f0e1b9] bg-[#fffaf0] p-5">
          <h2 className="font-semibold text-[#795f2d]">Document review flags</h2>
          <ul className="mt-3 list-disc space-y-2 pl-5 text-xs leading-5 text-[#7c6a48]">
            {report.reviewFlags.map((flag) => <li key={flag}>{flag}</li>)}
          </ul>
        </section>
      ) : null}

      <section className="mt-6 rounded-2xl border border-[#e2edf5] bg-white p-5 sm:p-6">
        <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
          <div>
            <h2 className="font-display text-xl font-semibold tracking-[-.05em]">All parameters</h2>
            <p className="mt-1 text-xs text-[#879bad]">Reference ranges are shown only when extracted from the report.</p>
          </div>
          <div className="flex items-center gap-2 rounded-lg border border-[#e0eaf2] px-3">
            <Search className="size-3.5 text-[#9aabba]" />
            <input value={search} onChange={(event) => setSearch(event.target.value)} placeholder="Search parameters" className="w-36 bg-transparent py-2 text-xs outline-none" />
          </div>
        </div>
        <div className="mt-5 overflow-x-auto">
          <table className="w-full min-w-[700px] text-left text-sm">
            <thead>
              <tr className="border-b border-[#edf2f6] text-[10px] uppercase tracking-[.12em] text-[#9aabba]">
                <th className="pb-3">Parameter</th><th className="pb-3">Result</th><th className="pb-3">Unit</th>
                <th className="pb-3">Report range</th><th className="pb-3">Status</th><th className="pb-3">Page</th>
              </tr>
            </thead>
            <tbody>
              {visible.map((item, index) => (
                <ParameterRow
                  key={`${item.name}-${item.sourcePage ?? 'unknown'}-${index}`}
                  item={item}
                />
              ))}
            </tbody>
          </table>
          {!visible.length && <div className="grid place-items-center py-10 text-sm text-[#879bad]">No extracted parameters match this search.</div>}
        </div>
      </section>

      <div className="mt-6 flex gap-3 rounded-xl border border-[#dbeaf3] bg-[#f3f9fd] p-4 text-xs leading-5 text-[#70869a]">
        <FileHeart className="mt-0.5 size-4 shrink-0 text-[#3182ce]" />
        HealthLens provides informational assistance for understanding laboratory report data. It does not provide medical diagnosis or replace professional medical advice.
      </div>
    </div>
  )
}

function SummaryCard({ label, value, warning = false }: { label: string; value: number; warning?: boolean }) {
  return (
    <div className={`summary-panel ${warning ? 'warning' : ''}`}>
      <p>{label}</p><strong>{value}</strong>
    </div>
  )
}

function ParameterRow({ item }: { item: LabParameter }) {
  const tone = getStatusTone(item.status)
  const tones: Record<string, string> = {
    normal: 'bg-[#e8f8ef] text-[#299362]',
    high: 'bg-[#fff5df] text-[#9a6711]',
    low: 'bg-[#fff0f0] text-[#b84f4f]',
    unavailable: 'bg-[#f0f3f6] text-[#64748b]',
  }
  const statusLabel = item.status === 'Unavailable'
    ? 'Range not available'
    : item.status
  return (
    <tr className="border-b border-[#f0f4f7] last:border-0">
      <td className="py-4 font-semibold text-[#315675]">{item.name}</td>
      <td className="py-4 font-semibold text-[#315675]">
        {item.numericValue ?? item.value ?? 'Unavailable'}
        {item.numericValue !== null && item.value && String(item.numericValue) !== item.value && (
          <span className="mt-1 block text-[10px] font-normal text-[#8297aa]">OCR read: {item.value}</span>
        )}
      </td>
      <td className="py-4 text-xs text-[#7d93a6]">
        {item.unit ?? '—'}
        {item.unitSource === 'existing_configuration' && <span className="mt-1 block text-[10px]">assumed unit</span>}
      </td>
      <td className="py-4 text-xs text-[#7d93a6]">{item.range ?? 'Not extracted'}</td>
      <td className="py-4">
        <span className={`inline-flex items-center gap-2 rounded-full px-2.5 py-1 text-[10px] font-semibold ${tones[tone]}`}>
          <span className="size-1.5 rounded-full bg-current" />{statusLabel}
        </span>
      </td>
      <td className="py-4 text-xs text-[#7d93a6]">{item.sourcePage ?? '—'}</td>
    </tr>
  )
}
