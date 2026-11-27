'use client'

import Link from 'next/link'
import { useRouter } from 'next/navigation'
import { FormEvent, useState } from 'react'
import { createClient } from '@/lib/supabase/client'

export function PasswordResetForm() {
  const router = useRouter()
  const supabase = createClient()
  const [password, setPassword] = useState('')
  const [confirm, setConfirm] = useState('')
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  async function submit(event: FormEvent) {
    event.preventDefault()
    setError('')
    if (!supabase) {
      setError('Account sign-in is not configured. Please contact the site administrator.')
      return
    }
    if (password.length < 8) {
      setError('Use at least 8 characters for your password.')
      return
    }
    if (password !== confirm) {
      setError('Passwords do not match.')
      return
    }

    setBusy(true)
    try {
      const { error: updateError } = await supabase.auth.updateUser({ password })
      if (updateError) throw updateError
      router.replace('/dashboard')
      router.refresh()
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : 'Password could not be updated.')
    } finally {
      setBusy(false)
    }
  }

  return (
    <main className="grid min-h-screen place-items-center bg-[#f5f9ff] px-5 py-12">
      <section className="w-full max-w-md rounded-3xl border border-[#e3edf5] bg-white p-7 shadow-sm sm:p-9">
        <h1 className="font-display text-3xl font-semibold tracking-[-.06em] text-[#142d4e]">Set a new password</h1>
        <p className="mt-3 text-sm leading-6 text-[#71879a]">Choose a new password for your HealthLens account.</p>
        <form onSubmit={submit} className="mt-7 flex flex-col gap-5">
          <label className="field-label">
            New password
            <input
              className="field-input"
              type="password"
              autoComplete="new-password"
              minLength={8}
              required
              value={password}
              onChange={(event) => setPassword(event.target.value)}
            />
          </label>
          <label className="field-label">
            Confirm new password
            <input
              className="field-input"
              type="password"
              autoComplete="new-password"
              minLength={8}
              required
              value={confirm}
              onChange={(event) => setConfirm(event.target.value)}
            />
          </label>
          {error && <p className="rounded-xl bg-[#fff1f1] px-3 py-2 text-xs font-medium text-[#b84f4f]" role="alert">{error}</p>}
          <button
            disabled={busy || !supabase}
            className="rounded-xl bg-[#3182ce] py-3.5 text-sm font-semibold text-white disabled:cursor-not-allowed disabled:opacity-50"
          >
            {busy ? 'Updating…' : 'Update password'}
          </button>
        </form>
        <Link href="/login" className="mt-6 inline-block text-sm font-semibold text-[#3182ce]">Back to sign in</Link>
      </section>
    </main>
  )
}
