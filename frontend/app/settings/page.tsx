'use client'

import { AppShell } from '@/components/app-shell'
import { getCurrentAccount } from '@/lib/api'
import { Database, Moon, ShieldCheck, Sun, UserRound } from 'lucide-react'
import Link from 'next/link'
import { useEffect, useState } from 'react'

export default function SettingsPage() {
  const [dark, setDark] = useState(false)
  const [account, setAccount] = useState<{ fullName: string; email: string } | null>(null)

  useEffect(() => {
    setDark(document.documentElement.classList.contains('dark'))
    void getCurrentAccount().then(setAccount).catch(() => setAccount(null))
  }, [])

  const toggleTheme = () => {
    const next = !dark
    setDark(next)
    document.documentElement.classList.toggle('dark', next)
    window.localStorage.setItem('healthlens-theme', next ? 'dark' : 'light')
  }

  return (
    <AppShell protectedRoute>
      <div className="max-w-3xl">
        <p className="text-sm font-semibold text-[#3182ce]">Preferences</p>
        <h1 className="mt-2 font-display text-4xl font-semibold tracking-[-.07em] text-[#142d4e]">Settings</h1>
        <p className="mt-3 text-sm text-[#71879a]">Account and local data information.</p>

        <div className="mt-8 flex flex-col gap-4">
          <div className="settings-row">
            <div className="flex items-start gap-3">
              <span className="settings-icon"><Moon className="size-4" /></span>
              <div>
                <h2>Appearance</h2>
                <p>Switch between the light and low-glare dark theme.</p>
              </div>
            </div>
            <button onClick={toggleTheme} className="theme-switch" aria-pressed={dark}>
              <span>{dark ? <Moon className="size-3" /> : <Sun className="size-3" />}</span>
              {dark ? 'Dark mode' : 'Light mode'}
            </button>
          </div>

          <div className="settings-row">
            <div className="flex items-start gap-3">
              <span className="settings-icon"><UserRound className="size-4" /></span>
              <div>
                <h2>Signed-in account</h2>
                <p>{account?.fullName || 'Loading account…'}{account?.email ? ` · ${account.email}` : ''}</p>
              </div>
            </div>
            <span className="rounded-full bg-[#e8f8ef] px-3 py-1 text-[10px] font-semibold text-[#299362]">Local account</span>
          </div>

          <div className="settings-row">
            <div className="flex items-start gap-3">
              <span className="settings-icon"><Database className="size-4" /></span>
              <div>
                <h2>Database location</h2>
                <p>Accounts and analyzed report records are saved in <code>backend\data\healthlens.sqlite3</code> on this computer.</p>
              </div>
            </div>
            <span className="text-xs font-semibold text-[#9aabba]">SQLite</span>
          </div>

          <div className="settings-row">
            <div className="flex items-start gap-3">
              <span className="settings-icon"><ShieldCheck className="size-4" /></span>
              <div>
                <h2>Local processing</h2>
                <p>Uploaded files are processed by the local FastAPI service and removed after successful analysis. Report data is not synced to cloud storage.</p>
                <Link href="/privacy" className="mt-2 inline-block text-xs font-semibold text-[#3182ce] underline">Read privacy notice</Link>
              </div>
            </div>
            <span className="rounded-full bg-[#fff4df] px-3 py-1 text-[10px] font-semibold text-[#9a6b1a]">Local only</span>
          </div>
        </div>
        <p className="mt-6 text-[11px] leading-5 text-[#9aabba]">
          This local academic prototype does not encrypt report values in the SQLite database. Do not use real patient reports.
        </p>
      </div>
    </AppShell>
  )
}
