'use client'

import Link from 'next/link'
import { usePathname, useRouter } from 'next/navigation'
import {
  FileHeart,
  LayoutDashboard,
  Lock,
  LogOut,
  Menu,
  Moon,
  Settings,
  Sun,
  Upload,
  UserRound,
  X,
} from 'lucide-react'
import { ReactNode, useEffect, useState } from 'react'
import { getCurrentAccount, signOut } from '@/lib/api'

const items = [
  { href: '/dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { href: '/upload', label: 'Upload report', icon: Upload },
  { href: '/dashboard#history', label: 'Report history', icon: FileHeart },
]

export function AppShell({ children, protectedRoute = false }: { children: ReactNode; protectedRoute?: boolean }) {
  const pathname = usePathname()
  const router = useRouter()
  const [open, setOpen] = useState(false)
  const [dark, setDark] = useState(false)
  const [profileOpen, setProfileOpen] = useState(false)
  const [blocked, setBlocked] = useState(protectedRoute)
  const [account, setAccount] = useState<{ name: string; email: string } | null>(null)
  const [authError, setAuthError] = useState('')

  useEffect(() => {
    const saved = window.localStorage.getItem('healthlens-theme') === 'dark'
    setDark(saved)
    document.documentElement.classList.toggle('dark', saved)
    let active = true
    getCurrentAccount()
      .then((user) => {
        if (!active) return
        setAccount({ name: user.fullName, email: user.email })
        setBlocked(false)
      })
      .catch((cause: Error) => {
        if (!active) return
        setAccount(null)
        setBlocked(protectedRoute)
        if (cause.message !== 'Sign in to continue.') setAuthError(cause.message)
      })
    return () => {
      active = false
    }
  }, [protectedRoute])

  const toggleTheme = () => {
    const next = !dark
    setDark(next)
    document.documentElement.classList.toggle('dark', next)
    window.localStorage.setItem('healthlens-theme', next ? 'dark' : 'light')
  }
  const logout = async () => {
    try {
      await signOut()
    } catch (cause) {
      setAuthError(`Could not sign out: ${cause instanceof Error ? cause.message : 'Unknown error.'}`)
      return
    }
    router.replace('/login')
    router.refresh()
  }

  return (
    <div className="app-shell min-h-screen bg-[#f5f9ff] text-[#142d4e]">
      <header className="flex h-16 items-center justify-between border-b border-[#e4edf5] bg-white px-5 lg:hidden">
        <Link href="/dashboard" className="font-display text-lg font-semibold tracking-[-.05em]">
          Health<span className="text-[#3182ce]">Lens</span>
        </Link>
        <button onClick={() => setOpen(!open)} className="grid size-10 place-items-center rounded-xl border border-[#e3edf5] text-[#315675]" aria-label="Toggle menu">
          {open ? <X /> : <Menu />}
        </button>
      </header>

      <aside className={`fixed inset-y-0 left-0 z-30 flex w-64 flex-col border-r border-[#e4edf5] bg-white p-5 transition-transform lg:translate-x-0 ${open ? 'translate-x-0' : '-translate-x-full'}`}>
        <div className="flex items-center justify-between">
          <Link href="/" className="font-display text-xl font-semibold tracking-[-.06em]">
            Health<span className="text-[#3182ce]">Lens</span>
          </Link>
          <button className="lg:hidden" onClick={() => setOpen(false)} aria-label="Close menu"><X className="size-5" /></button>
        </div>
        <nav className="mt-12 flex flex-col gap-1" aria-label="Main navigation">
          {items.map(({ href, label, icon: Icon }) => {
            const active = pathname === href.split('#')[0]
            return (
              <Link
                key={href}
                href={href}
                onClick={() => setOpen(false)}
                className={`flex items-center gap-3 rounded-xl px-3 py-3 text-sm font-medium transition-colors ${active ? 'bg-[#eaf5ff] text-[#3182ce]' : 'text-[#70859a] hover:bg-[#f5f9ff] hover:text-[#3182ce]'}`}
              >
                <Icon className="size-4" />{label}
              </Link>
            )
          })}
        </nav>
        <div className="mt-auto flex flex-col gap-1">
          <Link href="/settings" className="flex items-center gap-3 rounded-xl px-3 py-3 text-sm font-medium text-[#70859a] hover:bg-[#f5f9ff]">
            <Settings className="size-4" />Settings
          </Link>
          <button onClick={toggleTheme} className="flex items-center gap-3 rounded-xl px-3 py-3 text-sm font-medium text-[#70859a] hover:bg-[#f5f9ff]" aria-pressed={dark}>
            {dark ? <Sun className="size-4" /> : <Moon className="size-4" />}{dark ? 'Light mode' : 'Dark mode'}
          </button>
          <button onClick={logout} className="flex items-center gap-3 rounded-xl px-3 py-3 text-sm font-medium text-[#70859a] hover:bg-[#fff3f3] hover:text-[#b84f4f]">
            <LogOut className="size-4" />Log out
          </button>
          <div className="mt-4 rounded-2xl bg-[#f3f9fd] p-3">
            <p className="text-xs font-semibold text-[#315675]">Your account</p>
            <p className="mt-1 text-[11px] leading-5 text-[#8297aa]">
              Reports are associated with your signed-in account.
            </p>
          </div>
        </div>
      </aside>

      <div className="lg:pl-64">
        <div className="flex justify-end gap-2 px-5 pt-5 sm:px-8 lg:px-12">
          <div className="relative">
            <button onClick={() => setProfileOpen(!profileOpen)} className="grid size-10 place-items-center rounded-xl bg-[#d9f1ff] text-sm font-semibold text-[#3182ce]" aria-label="Open user profile">
              <UserRound className="size-4" />
            </button>
            {profileOpen && (
              <div className="popover-card right-0">
                <p className="font-semibold text-[#315675]">{account?.name || 'HealthLens account'}</p>
                {account?.email && <p className="mt-1 text-xs text-[#7d93a6]">{account.email}</p>}
                <button onClick={logout} className="mt-3 text-xs font-semibold text-[#b84f4f]">Log out</button>
              </div>
            )}
          </div>
        </div>
        <main className="mx-auto max-w-[1400px] px-5 py-7 sm:px-8 lg:px-12 lg:py-6">
          {blocked ? (
            <div className="mx-auto mt-16 max-w-md rounded-3xl border border-[#e2edf5] bg-white p-8 text-center shadow-[0_18px_50px_rgba(52,101,137,.07)]">
              <span className="mx-auto grid size-14 place-items-center rounded-2xl bg-[#fff3df] text-[#c98b22]"><Lock className="size-6" /></span>
              <h1 className="mt-5 font-display text-2xl font-semibold tracking-[-.05em]">Sign in to continue</h1>
              <p className="mt-3 text-sm leading-6 text-[#7d93a6]">Sign in to access your account and saved reports.</p>
              <Link href={`/login?next=${encodeURIComponent(pathname)}`} className="mt-6 inline-flex rounded-xl bg-[#3182ce] px-4 py-3 text-sm font-semibold text-white">Go to sign in</Link>
            </div>
          ) : children}
          {authError && <p className="mx-auto mt-5 max-w-xl rounded-xl bg-[#fff1f1] p-3 text-xs text-[#b84f4f]" role="alert">{authError}</p>}
        </main>
      </div>
    </div>
  )
}
