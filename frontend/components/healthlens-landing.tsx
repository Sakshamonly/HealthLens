'use client'

import { useState } from 'react'
import Link from 'next/link'
import {
  ArrowRight,
  BarChart3,
  Check,
  FileHeart,
  FileCheck2,
  Fingerprint,
  HeartPulse,
  LayoutDashboard,
  Menu,
  ShieldCheck,
  Sparkles,
  Target,
  TrendingUp,
  Upload,
  X,
  Zap,
} from 'lucide-react'
import { ContactModal } from './contact-modal'
import { PrivacyPolicyModal } from './privacy-policy-modal'

const navItems = [
  { label: 'Features', href: '#features' },
  { label: 'How it works', href: '#how-it-works' },
  { label: 'About', href: '#about' },
]

const features = [
  { icon: Sparkles, title: 'Smart report extraction', description: 'Turn dense lab documents into a clean, structured view in moments.' },
  { icon: LayoutDashboard, title: 'Clear result overview', description: 'See your values, reference ranges and status at a glance.' },
  { icon: Target, title: 'Anomaly identification', description: 'Spot values outside the provided range without digging through pages.' },
  { icon: TrendingUp, title: 'Health trend tracking', description: 'Follow how your results move over time with simple visual context.' },
]

function Logo() {
  return (
    <Link href="/" className="flex items-center gap-2.5" aria-label="HealthLens home">
      <span className="grid size-9 place-items-center rounded-xl bg-[#0d66c9] text-white shadow-[0_6px_16px_rgba(13,102,201,0.28)]">
        <HeartPulse className="size-5" strokeWidth={2.4} />
      </span>
      <span className="font-display text-[1.1rem] font-semibold tracking-[-0.04em] text-[#0b1d33]">HealthLens</span>
    </Link>
  )
}

function DashboardPreview() {
  return (
    <div className="relative mx-auto w-full max-w-[610px] animate-float-slow">
      <div className="absolute -inset-6 rounded-[3rem] bg-[#6fcbff]/20 blur-3xl" />
      <div className="relative overflow-hidden rounded-[1.7rem] border border-white/80 bg-white/90 p-2 shadow-[0_28px_70px_rgba(8,78,142,0.25)] backdrop-blur-sm sm:p-3">
        <div className="min-h-[330px] overflow-hidden rounded-[1.2rem] border border-[#dbeaf6] bg-[#f8fbff]">
          <div className="flex items-center gap-2 border-b border-[#e1edf6] bg-white px-5 py-4 text-sm font-semibold text-[#163353]">
            <span className="grid size-7 place-items-center rounded-lg bg-[#e5f3ff] text-[#0d66c9]"><HeartPulse className="size-4" /></span>
            HealthLens · Local workspace
          </div>
          <div className="grid min-h-[280px] place-items-center p-6 text-center sm:p-10">
            <div className="max-w-sm">
              <span className="mx-auto grid size-14 place-items-center rounded-2xl bg-[#eaf7ff] text-[#0d83cf]"><FileHeart className="size-7" /></span>
              <p className="mt-5 text-[10px] font-semibold uppercase tracking-[.16em] text-[#7c93a9]">Your account workspace</p>
              <h3 className="mt-2 font-display text-2xl font-semibold tracking-[-.05em] text-[#0d2744]">Only your saved reports appear here.</h3>
              <p className="mt-3 text-sm leading-6 text-[#7890a5]">Create an account to start. No example patient records or sample results are used.</p>
              <div className="mt-5 inline-flex rounded-full border border-[#d9eaf4] bg-white px-4 py-2 text-xs font-medium text-[#5c7891]">Saved locally in your SQLite database</div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

export function HealthLensLanding() {
  const [menuOpen, setMenuOpen] = useState(false)
  const [contactOpen, setContactOpen] = useState(false)
  const [privacyOpen, setPrivacyOpen] = useState(false)

  return <main className="min-h-screen overflow-hidden bg-[#fbfdff] text-[#102b47]">
    <section className="hero-sky relative">
      <div className="hero-cloud hero-cloud-one" /><div className="hero-cloud hero-cloud-two" />
      <div className="relative mx-auto max-w-7xl px-5 pb-16 sm:px-8 lg:px-12 lg:pb-24">
        <header className="flex h-20 items-center justify-between"><Logo /><nav className="hidden items-center gap-9 lg:flex">{navItems.map((item) => <a key={item.label} href={item.href} className="text-[13px] font-medium text-[#54718d] transition-colors hover:text-[#0d66c9]">{item.label}</a>)}</nav><div className="hidden items-center gap-5 sm:flex"><Link href="/login" className="text-[13px] font-semibold text-[#31526e] transition-colors hover:text-[#0d66c9]">Log in</Link><Link href="/upload" className="rounded-full bg-[#0e66c7] px-5 py-2.5 text-[12px] font-semibold text-white shadow-[0_8px_18px_rgba(13,102,201,0.22)] transition-all hover:-translate-y-0.5 hover:bg-[#0956ad]">Get started</Link></div><button className="grid size-10 place-items-center rounded-full border border-white/70 bg-white/50 text-[#183752] sm:hidden" onClick={() => setMenuOpen(!menuOpen)} aria-label={menuOpen ? 'Close navigation menu' : 'Open navigation menu'} aria-expanded={menuOpen}>{menuOpen ? <X className="size-5" /> : <Menu className="size-5" />}</button></header>
        {menuOpen && <nav className="mb-5 flex flex-col gap-4 rounded-2xl border border-white/70 bg-white/70 p-5 shadow-lg backdrop-blur-md sm:hidden">{navItems.map((item) => <a key={item.label} href={item.href} onClick={() => setMenuOpen(false)} className="text-sm font-medium text-[#31526e]">{item.label}</a>)}<Link href="/login" onClick={() => setMenuOpen(false)} className="text-sm font-medium text-[#31526e]">Log in</Link><Link href="/upload" onClick={() => setMenuOpen(false)} className="text-sm font-semibold text-[#0d66c9]">Get started <ArrowRight className="ml-1 inline size-4" /></Link></nav>}
        <div className="grid items-center gap-12 pt-12 lg:grid-cols-[0.86fr_1.14fr] lg:gap-12 lg:pt-20"><div className="relative z-10 max-w-xl"><div className="mb-5 inline-flex items-center gap-2 rounded-full border border-white/80 bg-white/40 px-3 py-1.5 text-[11px] font-semibold tracking-wide text-[#24628e] backdrop-blur-sm"><span className="size-1.5 rounded-full bg-[#26a7df] shadow-[0_0_0_4px_rgba(38,167,223,0.14)]" />A calmer way to read your health</div><h1 className="font-display text-[3.35rem] font-semibold leading-[0.98] tracking-[-0.075em] text-[#0a2745] sm:text-[4.7rem]">Understand your health. <span className="text-[#0d82cd]">One report at a time.</span></h1><p className="mt-6 max-w-md text-[15px] leading-7 text-[#55748f]">HealthLens helps you understand your laboratory reports with clear insights, organized results and meaningful health trends - All in one place.</p><div className="mt-8 flex flex-wrap items-center gap-3"><Link href="/upload" className="group inline-flex items-center gap-2 rounded-full bg-[#0d66c9] px-5 py-3 text-[13px] font-semibold text-white shadow-[0_12px_25px_rgba(13,102,201,0.23)] transition-all hover:-translate-y-1 hover:bg-[#0956ad]">Analyze your report <ArrowRight className="size-4 transition-transform group-hover:translate-x-0.5" /></Link><a href="#features" className="inline-flex items-center gap-2 rounded-full border border-white/80 bg-white/35 px-5 py-3 text-[13px] font-semibold text-[#315b7c] backdrop-blur-sm transition-all hover:bg-white/75">Explore features</a></div><div className="mt-9 flex items-center gap-3 text-[11px] text-[#6b879d]"><span className="grid size-7 place-items-center rounded-full bg-white/60 text-[#2581b7]"><ShieldCheck className="size-4" /></span>Built with clarity, privacy and care.</div></div><DashboardPreview /></div>
      </div>
    </section>

    <section className="border-y border-[#e7f0f6] bg-white/80"><div className="mx-auto grid max-w-7xl grid-cols-2 gap-5 px-5 py-6 sm:grid-cols-4 sm:px-8 lg:px-12">{[{ icon: Upload, text: 'Easy report upload' }, { icon: FileCheck2, text: 'Clear result presentation' }, { icon: BarChart3, text: 'Health trend tracking' }, { icon: Fingerprint, text: 'AI-powered insights' }].map(({ icon: Icon, text }) => <div key={text} className="flex items-center gap-2.5 text-[11px] font-semibold text-[#5c7891]"><Icon className="size-4 text-[#36a5d8]" />{text}</div>)}</div></section>

    <section id="about" className="mx-auto max-w-7xl px-5 py-24 sm:px-8 lg:px-12 lg:py-32"><div className="grid items-center gap-12 lg:grid-cols-[0.9fr_1.1fr]"><div><p className="eyebrow">A clearer starting point</p><h2 className="section-title mt-4">Healthcare reports, made easier to understand.</h2><p className="mt-6 max-w-lg text-[15px] leading-7 text-[#6d8499]">HealthLens gives your lab results a calmer, more organized home. We turn the hard-to-scan parts of a report into information you can navigate, revisit and discuss with your healthcare professional.</p><Link href="#how-it-works" className="mt-7 inline-flex items-center gap-2 text-[13px] font-semibold text-[#0d72c3] hover:text-[#084f91]">See how it works <ArrowRight className="size-4" /></Link></div><div className="grid gap-3 sm:grid-cols-2"><div className="info-card bg-[#eaf7ff] sm:translate-y-7"><span className="icon-tile bg-white text-[#0d83cf]"><FileHeart className="size-5" /></span><h3>Less searching.</h3><p>Your key values are grouped into a view that feels simple to scan.</p></div><div className="info-card bg-[#f6f8fb]"><span className="icon-tile bg-white text-[#43708d]"><HeartPulse className="size-5" /></span><h3>More context.</h3><p>Reference ranges and trends sit alongside your results, not buried below them.</p></div></div></div></section>

    <section id="how-it-works" className="bg-[#f3f9fd] px-5 py-24 sm:px-8 lg:px-12 lg:py-32"><div className="mx-auto max-w-7xl"><div className="max-w-xl"><p className="eyebrow">The simple flow</p><h2 className="section-title mt-4">Three simple steps to get started.</h2></div><div className="mt-14 grid gap-4 lg:grid-cols-3">{[{ n: '01', icon: Upload, title: 'Upload your report', text: 'Upload your laboratory report in a supported format.' }, { n: '02', icon: Zap, title: 'Intelligent extraction', text: 'Extract and organize relevant test parameters and values.' }, { n: '03', icon: Check, title: 'Understand your results', text: 'View ranges, indicators, observations and trends.' }].map(({ n, icon: Icon, title, text }) => <div key={n} className="relative rounded-[1.4rem] border border-white bg-white p-6 shadow-[0_12px_35px_rgba(52,101,137,0.06)] transition-all hover:-translate-y-1 hover:shadow-[0_18px_42px_rgba(52,101,137,0.11)]"><div className="flex items-start justify-between"><span className="text-xs font-semibold tracking-[0.18em] text-[#9bcce7]">{n}</span><span className="icon-tile size-10 bg-[#eaf7ff] text-[#0d83cf]"><Icon className="size-4" /></span></div><h3 className="mt-10 text-lg font-semibold tracking-[-0.04em] text-[#163651]">{title}</h3><p className="mt-2 text-sm leading-6 text-[#7790a5]">{text}</p></div>)}</div></div></section>

    <section id="features" className="mx-auto max-w-7xl px-5 py-24 sm:px-8 lg:px-12 lg:py-32"><div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-end"><div><p className="eyebrow">Built around your questions</p><h2 className="section-title mt-4 max-w-xl">Everything you need to understand your reports.</h2></div><p className="max-w-xs text-sm leading-6 text-[#7a91a5]">Thoughtful tools for making sense of information, without making medical decisions for you.</p></div><div className="mt-12 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">{features.map(({ icon: Icon, title, description }) => <div key={title} className="feature-card"><span className="icon-tile bg-[#eaf7ff] text-[#0d83cf]"><Icon className="size-5" /></span><h3 className="mt-8 text-[17px] font-semibold tracking-[-0.04em] text-[#163651]">{title}</h3><p className="mt-3 text-sm leading-6 text-[#7b91a5]">{description}</p></div>)}</div></section>

    <section className="mx-auto max-w-7xl px-5 pb-24 sm:px-8 lg:px-12 lg:pb-32"><div className="rounded-[2rem] border border-[#e1eff7] bg-[#f3faff] p-7 sm:p-10 lg:p-14"><div className="flex flex-col justify-between gap-8 lg:flex-row lg:items-end"><div><p className="eyebrow">CURRENTLY SUPPORTED</p><h2 className="section-title mt-4">Start with your CBC report.</h2><p className="mt-4 max-w-lg text-sm leading-6 text-[#7890a5]">HealthLens currently analyzes CBC reports in this prototype. Support for additional report types will be added after testing.</p></div><div className="flex flex-wrap gap-3"><span className="inline-flex items-center gap-2 rounded-full bg-[#0d66c9] px-4 py-2.5 text-xs font-semibold text-white"><Check className="size-3.5" /> CBC · supported</span><span className="inline-flex items-center gap-2 rounded-full border border-[#d9eaf4] bg-white px-4 py-2.5 text-xs font-semibold text-[#86a0b3]">Lipid Profile · in testing</span><span className="inline-flex items-center gap-2 rounded-full border border-[#d9eaf4] bg-white px-4 py-2.5 text-xs font-semibold text-[#86a0b3]">Thyroid Profile · in testing</span><span className="inline-flex items-center gap-2 rounded-full border border-[#d9eaf4] bg-white px-4 py-2.5 text-xs font-semibold text-[#86a0b3]">Liver Function Test (LFT) · in testing</span><span className="inline-flex items-center gap-2 rounded-full border border-[#d9eaf4] bg-white px-4 py-2.5 text-xs font-semibold text-[#86a0b3]">Kidney Function Test (KFT) · in testing</span></div></div></div></section>

    <section className="mx-5 mb-10 overflow-hidden rounded-[2rem] bg-[#0b64c5] px-6 py-16 text-center shadow-[0_20px_50px_rgba(13,102,201,0.18)] sm:mx-8 lg:mx-12 lg:px-12"><div className="relative mx-auto max-w-2xl"><div className="absolute left-1/2 top-1/2 size-72 -translate-x-1/2 -translate-y-1/2 rounded-full bg-[#44baf2]/25 blur-3xl" /><div className="relative"><p className="text-[11px] font-semibold uppercase tracking-[0.18em] text-[#a8e5ff]">A better next step</p><h2 className="mt-4 font-display text-4xl font-semibold tracking-[-0.07em] text-white sm:text-5xl">Take a clearer look at your health.</h2><p className="mx-auto mt-5 max-w-md text-sm leading-6 text-blue-100">Start organizing and understanding your laboratory reports with HealthLens.</p><Link href="/upload" className="mt-8 inline-flex items-center gap-2 rounded-full bg-white px-5 py-3 text-[13px] font-semibold text-[#0d66c9] transition-all hover:-translate-y-1 hover:bg-[#effaff]">Get started <ArrowRight className="size-4" /></Link></div></div></section>

    <footer className="border-t border-[#e7eff5] bg-white px-5 py-12 sm:px-8 lg:px-12"><div className="mx-auto flex max-w-7xl flex-col gap-10 sm:flex-row sm:justify-between"><div className="max-w-xs"><Logo /><p className="mt-4 text-sm leading-6 text-[#7c91a4]">A calmer, clearer way to understand your laboratory reports.</p></div><div className="grid grid-cols-2 gap-x-12 gap-y-4 text-sm text-[#698198]"><a href="#about" className="hover:text-[#0d66c9]">About</a><a href="#features" className="hover:text-[#0d66c9]">Features</a><button type="button" onClick={() => setContactOpen(true)} className="text-left hover:text-[#0d66c9]">Contact</button><button type="button" onClick={() => setPrivacyOpen(true)} className="text-left hover:text-[#0d66c9]">Privacy policy</button></div></div><div id="medical-disclaimer" className="mx-auto mt-10 flex max-w-7xl flex-col gap-2 border-t border-[#edf2f6] pt-5 text-[11px] leading-5 text-[#9aaaba] sm:flex-row sm:items-baseline sm:justify-between"><p>HealthLens is an informational tool and does not replace professional medical advice, diagnosis or treatment.</p><p className="text-left sm:text-right">© 2026 HealthLens. All rights reserved.</p></div></footer>
    <ContactModal open={contactOpen} onClose={() => setContactOpen(false)} />
    <PrivacyPolicyModal open={privacyOpen} onClose={() => setPrivacyOpen(false)} onContact={() => { setPrivacyOpen(false); setContactOpen(true) }} />
  </main>
}
