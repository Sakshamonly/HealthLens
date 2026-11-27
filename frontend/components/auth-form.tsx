'use client'

import Link from 'next/link'
import { useRouter } from 'next/navigation'
import { Eye, EyeOff, HeartPulse, ShieldCheck } from 'lucide-react'
import { FormEvent, useState } from 'react'
import { createClient } from '@/lib/supabase/client'
import { createAccount, signIn } from '@/lib/api'

export function AuthForm({ mode }: { mode: 'login' | 'signup' }) {
  const router = useRouter()
  const localAuth = process.env.NEXT_PUBLIC_AUTH_MODE !== 'supabase'
  const supabase = createClient()
  const isLogin = mode === 'login'
  const [showPassword, setShowPassword] = useState(false)
  const [showConfirm, setShowConfirm] = useState(false)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')
  const [busy, setBusy] = useState(false)
  const [name, setName] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [confirm, setConfirm] = useState('')

  const submit = async (event: FormEvent) => {
    event.preventDefault()
    setError('')
    setNotice('')
    if (!localAuth && !supabase) {
      setError('Account sign-in is not configured. Please contact the site administrator.')
      return
    }
    if (!email.includes('@')) {
      setError('Enter a valid email address.')
      return
    }
    if (password.length < 8) {
      setError('Use at least 8 characters for your password.')
      return
    }
    if (!isLogin && password !== confirm) {
      setError('Passwords do not match.')
      return
    }

    setBusy(true)
    try {
      if (isLogin) {
        if (localAuth) {
          await signIn(email, password)
        } else {
          const { error: signInError } = await supabase!.auth.signInWithPassword({ email, password })
          if (signInError) throw signInError
        }
        const requestedPath = new URLSearchParams(window.location.search).get('next')
        const nextPath = requestedPath?.startsWith('/') && !requestedPath.startsWith('//')
          ? requestedPath
          : '/dashboard'
        router.replace(nextPath)
        router.refresh()
      } else {
        if (localAuth) {
          await createAccount(name, email, password)
          router.replace('/dashboard')
          router.refresh()
        } else {
          const { data, error: signUpError } = await supabase!.auth.signUp({
            email,
            password,
            options: { data: { full_name: name.trim() } },
          })
          if (signUpError) throw signUpError
          if (data.session) {
            router.replace('/dashboard')
            router.refresh()
          } else {
            setNotice('Account created. Check your email to confirm your address, then sign in.')
          }
        }
      }
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : 'Account authentication failed.')
    } finally {
      setBusy(false)
    }
  }

  const sendPasswordReset = async () => {
    setError('')
    setNotice('')
    if (!supabase || localAuth) {
      setError('Account sign-in is not configured. Please contact the site administrator.')
      return
    }
    if (!email.includes('@')) {
      setError('Enter your account email address first.')
      return
    }

    setBusy(true)
    try {
      const { error: resetError } = await supabase.auth.resetPasswordForEmail(email, {
        redirectTo: `${window.location.origin}/auth/callback?next=/reset-password`,
      })
      if (resetError) throw resetError
      setNotice('If an account exists for this address, a password reset link has been sent.')
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : 'Password reset could not be started.')
    } finally {
      setBusy(false)
    }
  }

  return (
    <main className="min-h-screen bg-[#f5f9ff] lg:grid lg:grid-cols-[.9fr_1.1fr]">
      <section className="hidden bg-[linear-gradient(145deg,#bcecff,#eaf9ff)] p-12 lg:flex lg:flex-col lg:justify-between">
        <Link href="/" className="flex items-center gap-2 font-display text-lg font-semibold tracking-[-.05em] text-[#142d4e]">
          <span className="grid size-8 place-items-center rounded-lg bg-[#0d66c9] text-white"><HeartPulse className="size-4" /></span>
          HealthLens
        </Link>
        <div className="max-w-md">
          <p className="text-sm font-semibold uppercase tracking-[.18em] text-[#3182ce]">UNDERSTAND YOUR LAB REPORTS BETTER</p>
          <h1 className="mt-5 font-display text-5xl font-semibold leading-[1.02] tracking-[-.075em] text-[#142d4e]">Your lab reports, made easier to understand.</h1>
          <p className="mt-6 text-base leading-7 text-[#52718b]">Upload your health report, explore extracted parameters, and review the ranges printed by the laboratory.</p>
        </div>
        <p className="flex items-center gap-2 text-xs text-[#6c899f]"><ShieldCheck className="size-4 text-[#3182ce]" />Informational tool; not a medical diagnosis.</p>
      </section>

      <section className="flex items-center justify-center px-5 py-12 sm:px-8">
        <div className="w-full max-w-md">
          <Link href="/" className="font-display text-lg font-semibold tracking-[-.05em] text-[#142d4e] lg:hidden">Health<span className="text-[#3182ce]">Lens</span></Link>
          <div className="mt-12">
            <h2 className="mt-3 font-display text-4xl font-semibold tracking-[-.07em] text-[#142d4e]">
              {isLogin ? 'Welcome back' : 'Create your HealthLens account'}
            </h2>
            <p className="mt-3 text-sm leading-6 text-[#6c8195]">
              {isLogin ? 'Sign in to access your saved reports.' : 'Create an account to keep your reports in your account.'}
            </p>
            {localAuth && (
              <p className="mt-3 rounded-xl bg-[#eaf7ff] p-3 text-xs leading-5 text-[#315675]">
                Local accounts and analyzed reports are saved in this computer&apos;s SQLite database.
              </p>
            )}
            {!localAuth && !supabase && (
              <p className="mt-3 rounded-xl bg-[#fff4df] p-3 text-xs leading-5 text-[#785c29]">
                Account sign-in is unavailable until the site administrator configures the authentication provider.
              </p>
            )}
          </div>

          <form onSubmit={submit} className="mt-8 flex flex-col gap-5">
            {!isLogin && (
              <label className="field-label">
                Full name
                <input className="field-input" value={name} onChange={(event) => setName(event.target.value)} autoComplete="name" required />
              </label>
            )}
            <label className="field-label">
              Email address
              <input className="field-input" type="email" value={email} onChange={(event) => setEmail(event.target.value)} autoComplete="email" required />
            </label>
            <PasswordField label="Password" value={password} onChange={setPassword} visible={showPassword} onToggle={() => setShowPassword(!showPassword)} />
            {!isLogin && (
              <PasswordField label="Confirm password" value={confirm} onChange={setConfirm} visible={showConfirm} onToggle={() => setShowConfirm(!showConfirm)} />
            )}
            {isLogin && !localAuth && (
              <button
                type="button"
                onClick={() => void sendPasswordReset()}
                disabled={busy || !supabase}
                className="self-end text-xs font-semibold text-[#3182ce]"
              >
                Forgot password?
              </button>
            )}
            {error && <p className="rounded-xl bg-[#fff1f1] px-3 py-2 text-xs font-medium text-[#b84f4f]" role="alert">{error}</p>}
            {notice && <p className="rounded-xl bg-[#eaf7ff] px-3 py-2 text-xs font-medium text-[#315675]" role="status">{notice}</p>}
            <button
              disabled={(!localAuth && !supabase) || busy}
              className="rounded-xl bg-[#3182ce] py-3.5 text-sm font-semibold text-white shadow-[0_10px_20px_rgba(49,130,206,.2)] transition hover:bg-[#256eb1] disabled:cursor-not-allowed disabled:opacity-50"
            >
              {busy ? 'Please wait…' : isLogin ? 'Sign in' : 'Create account'}
            </button>
          </form>

          <p className="mt-7 text-center text-sm text-[#71879a]">
            {isLogin ? 'New to HealthLens?' : 'Already have an account?'}{' '}
            <Link href={isLogin ? '/signup' : '/login'} className="font-semibold text-[#3182ce]">
              {isLogin ? 'Create an account' : 'Sign in'}
            </Link>
          </p>
        </div>
      </section>
    </main>
  )
}

function PasswordField({
  label,
  value,
  onChange,
  visible,
  onToggle,
}: {
  label: string
  value: string
  onChange: (value: string) => void
  visible: boolean
  onToggle: () => void
}) {
  return (
    <label className="field-label">
      {label}
      <div className="relative">
        <input
          className="field-input pr-12"
          type={visible ? 'text' : 'password'}
          value={value}
          onChange={(event) => onChange(event.target.value)}
          autoComplete={label === 'Confirm password' ? 'new-password' : label === 'Password' ? 'current-password' : undefined}
          minLength={8}
          required
        />
        <button
          type="button"
          onClick={onToggle}
          className="absolute right-3 top-1/2 -translate-y-1/2 text-[#8aa0b2]"
          aria-label={visible ? `Hide ${label.toLowerCase()}` : `Show ${label.toLowerCase()}`}
        >
          {visible ? <EyeOff className="size-4" /> : <Eye className="size-4" />}
        </button>
      </div>
    </label>
  )
}
