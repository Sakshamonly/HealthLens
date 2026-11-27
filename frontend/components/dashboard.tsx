'use client'

import Link from 'next/link'
import { useEffect, useMemo, useState } from 'react'
import {
  ArrowUpRight,
  CalendarDays,
  FileHeart,
  Filter,
  Search,
  Trash2,
  TriangleAlert,
  Upload,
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
import { deleteReport, fetchReport, fetchReports, getCurrentAccount } from '@/lib/api'
import { HealthReport } from '@/lib/mock-data'

export function Dashboard() {
  const [reports, setReports] = useState<HealthReport[]>([])
  const [query, setQuery] = useState('')
  const [status, setStatus] = useState('All')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [userName, setUserName] = useState('')
  const [latestReport, setLatestReport] = useState<HealthReport | null>(null)
  const [deletingId, setDeletingId] = useState<string | null>(null)

  useEffect(() => {
    let active = true
    void getCurrentAccount()
      .then((account) => {
        if (active) setUserName(account.fullName)
      })
      .catch((cause: Error) => {
        if (active) setError(cause.message)
      })

    void fetchReports()
      .then(async (items) => {
        if (!active) return
        setReports(items)
        const latestAnalyzed = items.find((item) => item.status === 'Analysed')
        if (latestAnalyzed) {
          const details = await fetchReport(latestAnalyzed.id)
          if (active) setLatestReport(details)
        }
      })
      .catch((cause: Error) => {
        if (active) setError(cause.message)
      })
      .finally(() => {
        if (active) setLoading(false)
      })
    return () => {
      active = false
    }
  }, [])

  const filtered = useMemo(
    () => reports.filter((report) =>
      report.name.toLowerCase().includes(query.toLowerCase())
      && (status === 'All' || report.status === status),
    ),
    [query, reports, status],
  )
  const analyzed = reports.filter((report) => report.status === 'Analysed')
  const attention = reports.reduce((sum, report) => sum + report.attention, 0)
  const latest = reports[0]
  const trendParameter = latestReport?.parameters.find(
    (item) => (latestReport.history[item.name] || []).length > 0,
  )
  const trendPoints = trendParameter ? latestReport?.history[trendParameter.name] || [] : []

  async function removeReport(reportId: string) {
    if (!window.confirm('Delete this report and its saved analysis from your account?')) return
    setDeletingId(reportId)
    setError('')
    try {
      await deleteReport(reportId)
      const remaining = reports.filter((report) => report.id !== reportId)
      setReports(remaining)
      if (latestReport?.id === reportId) {
        const nextLatest = remaining.find((report) => report.status === 'Analysed')
        setLatestReport(nextLatest ? await fetchReport(nextLatest.id) : null)
      }
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : 'Could not delete the report.')
    } finally {
      setDeletingId(null)
    }
  }

  return (
    <div>
      <header>
        <p className="text-sm font-medium text-[#7b91a5]">
          {new Date().toLocaleDateString('en-US', { weekday: 'long', month: 'long', day: 'numeric', year: 'numeric', timeZone: 'UTC' })}
        </p>
        <h1 className="mt-2 font-display text-3xl font-semibold tracking-[-.06em] text-[#142d4e] sm:text-4xl">
          {userName ? `Welcome, ${userName}` : 'Your dashboard'}
        </h1>
        <p className="mt-2 text-sm text-[#71879a]">Your reports and analysis history.</p>
      </header>

      <div className="mt-8 flex flex-col justify-between gap-4 rounded-2xl bg-[linear-gradient(110deg,#3182ce,#49a9dc)] p-6 text-white shadow-[0_14px_30px_rgba(49,130,206,.16)] sm:flex-row sm:items-center">
        <div>
          <p className="text-xs font-semibold uppercase tracking-[.16em] text-blue-100">Your next step</p>
          <h2 className="mt-2 font-display text-2xl font-semibold tracking-[-.05em]">Keep your reports in one clear place.</h2>
          <p className="mt-2 text-sm text-blue-100">Upload a report to extract supported CBC parameters.</p>
        </div>
        <Link href="/upload" className="inline-flex items-center justify-center gap-2 rounded-xl bg-white px-4 py-3 text-sm font-semibold text-[#3182ce] transition hover:-translate-y-0.5 hover:bg-[#f0faff]">
          <Upload className="size-4" /> Upload new report
        </Link>
      </div>

      <div className="mt-6 grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {[
          { label: 'Total reports', value: reports.length, icon: FileHeart },
          { label: 'Reports analysed', value: analyzed.length, icon: ArrowUpRight },
          { label: 'Outside report range', value: attention, icon: TriangleAlert },
          { label: 'Latest report', value: latest ? new Date(latest.uploadedAt).toLocaleDateString('en-US', { month: 'short', day: 'numeric' }) : '—', icon: CalendarDays },
        ].map(({ label, value, icon: Icon }) => (
          <div className="rounded-2xl border border-[#e3edf5] bg-white p-5" key={label}>
            <div className="flex items-center justify-between">
              <p className="text-xs font-medium text-[#8297aa]">{label}</p>
              <Icon className="size-4 text-[#63add6]" />
            </div>
            <p className="mt-4 font-display text-2xl font-semibold tracking-[-.06em] text-[#142d4e]">{value}</p>
            <p className="mt-1 text-[11px] text-[#9aabba]">This account only</p>
          </div>
        ))}
      </div>

      <div className="mt-8 grid gap-6 xl:grid-cols-[1.45fr_.8fr]">
        <section className="rounded-2xl border border-[#e3edf5] bg-white p-5 sm:p-6">
          <h2 className="font-display text-lg font-semibold tracking-[-.04em]">Report trends</h2>
          <p className="mt-1 text-xs text-[#879bad]">Only patient-linked report history can appear here.</p>
          <div className="mt-6 h-64 rounded-xl bg-[#f8fbfe] p-3">
            {trendParameter && trendPoints.length > 0 ? (
              <>
                <p className="mb-2 text-xs font-medium text-[#71879a]">{trendParameter.name} · account report history</p>
                <ResponsiveContainer width="100%" height="90%">
                  <AreaChart data={trendPoints}>
                    <CartesianGrid stroke="#edf3f7" vertical={false} />
                    <XAxis dataKey="date" tickLine={false} axisLine={false} />
                    <YAxis tickLine={false} axisLine={false} />
                    <Tooltip />
                    <Area type="monotone" dataKey="value" stroke="#3182ce" fill="#dff4ff" strokeWidth={3} />
                  </AreaChart>
                </ResponsiveContainer>
              </>
            ) : (
              <div className="grid h-full place-items-center px-5 text-center text-sm text-[#8ca0b2]">
                Trends appear after this account has multiple analyzed reports with the same parameter.
              </div>
            )}
          </div>
        </section>
        <section className="rounded-2xl border border-[#e3edf5] bg-white p-5 sm:p-6">
          <div className="flex items-center gap-2">
            <span className="grid size-8 place-items-center rounded-lg bg-[#eaf6ff] text-[#3182ce]"><TriangleAlert className="size-4" /></span>
            <div>
              <h2 className="font-display text-lg font-semibold tracking-[-.04em]">Informational observations</h2>
              <p className="text-[11px] text-[#9aabba]">Not medical advice</p>
            </div>
          </div>
          <p className="mt-6 text-sm leading-6 text-[#8297aa]">
            Open an analyzed report to review any informational model observations and interpretation warnings.
          </p>
        </section>
      </div>

      <section id="history" className="mt-8 rounded-2xl border border-[#e3edf5] bg-white p-5 sm:p-6">
        <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
          <div>
            <h2 className="font-display text-lg font-semibold tracking-[-.04em]">Recent reports</h2>
            <p className="mt-1 text-xs text-[#879bad]">Only reports associated with your signed-in account appear here.</p>
          </div>
          <div className="flex flex-col gap-2 sm:flex-row">
            <div className="flex items-center gap-2 rounded-lg border border-[#e0eaf2] px-3">
              <Search className="size-3.5 text-[#9aabba]" />
              <input value={query} onChange={(event) => setQuery(event.target.value)} placeholder="Search reports" className="w-full bg-transparent py-2 text-xs outline-none sm:w-36" />
            </div>
            <div className="flex items-center gap-2">
              <Filter className="size-4 text-[#9aabba]" />
              <select value={status} onChange={(event) => setStatus(event.target.value)} className="rounded-lg border border-[#e0eaf2] bg-white px-2 py-2 text-xs text-[#46667f]">
                <option>All</option><option>Analysed</option><option>Pending</option><option>Failed</option>
              </select>
            </div>
          </div>
        </div>

        {error && <p className="mt-5 rounded-xl bg-[#fff1f1] p-3 text-xs text-[#b84f4f]" role="alert">{error}</p>}
        <div className="mt-5 overflow-x-auto">
          <table className="w-full min-w-[650px] text-left text-sm">
            <thead>
              <tr className="border-b border-[#edf2f6] text-[10px] uppercase tracking-[.12em] text-[#9aabba]">
                <th className="pb-3 font-semibold">Report</th><th className="pb-3 font-semibold">Category</th>
                <th className="pb-3 font-semibold">Uploaded</th><th className="pb-3 font-semibold">Status</th>
                <th className="pb-3 font-semibold">Attention</th><th className="pb-3" />
              </tr>
            </thead>
            <tbody>
              {filtered.map((report) => (
                <tr key={report.id} className="border-b border-[#f0f4f7] last:border-0">
                  <td className="py-4 font-semibold text-[#315675]">
                    <div className="flex items-center gap-3">
                      <span className="grid size-8 place-items-center rounded-lg bg-[#eaf6ff] text-[#3182ce]"><FileHeart className="size-4" /></span>
                      <span className="max-w-56 truncate">{report.name}</span>
                    </div>
                  </td>
                  <td className="py-4 text-xs text-[#7d93a6]">{report.category}</td>
                  <td className="py-4 text-xs text-[#7d93a6]">{report.uploadedAt}</td>
                  <td className="py-4">
                    <span className={`rounded-full px-2.5 py-1 text-[10px] font-semibold ${report.status === 'Analysed' ? 'bg-[#e8f8ef] text-[#299362]' : report.status === 'Failed' ? 'bg-[#fff0f0] text-[#b84f4f]' : 'bg-[#fff5df] text-[#c98b22]'}`}>
                      {report.status}
                    </span>
                  </td>
                  <td className="py-4 text-xs text-[#7d93a6]">{report.attention || 'None'}</td>
                  <td className="py-4 text-right">
                    <div className="flex items-center justify-end gap-3">
                    {report.status === 'Analysed'
                      ? <Link href={`/upload?report=${encodeURIComponent(report.id)}`} className="text-xs font-semibold text-[#3182ce] hover:underline">View report</Link>
                      : <span className="text-xs text-[#a8b6c2]">{report.status === 'Failed' ? 'Retry at upload' : 'Not ready'}</span>}
                    <button
                      type="button"
                      onClick={() => void removeReport(report.id)}
                      disabled={deletingId === report.id}
                      aria-label={`Delete ${report.name}`}
                      className="rounded-md p-1 text-[#9aabba] hover:bg-[#fff1f1] hover:text-[#b84f4f] disabled:opacity-50"
                    >
                      <Trash2 className="size-4" />
                    </button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
          {loading && <div className="grid place-items-center py-10 text-sm text-[#879bad]">Loading report history…</div>}
          {!loading && !error && !filtered.length && (
            <div className="grid place-items-center py-10 text-sm text-[#879bad]">No reports yet. Upload a report to begin.</div>
          )}
        </div>
      </section>

      <p className="mt-6 text-center text-[11px] leading-5 text-[#9aabba]">
        HealthLens provides informational assistance and does not provide medical diagnosis.
      </p>
    </div>
  )
}
