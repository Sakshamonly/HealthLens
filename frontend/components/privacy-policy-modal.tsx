'use client'

import { useEffect } from 'react'
import { Mail, ShieldCheck, X } from 'lucide-react'

type PrivacyPolicyModalProps = {
  open: boolean
  onClose: () => void
  onContact: () => void
}

export function PrivacyPolicyModal({ open, onClose, onContact }: PrivacyPolicyModalProps) {
  useEffect(() => {
    if (!open) return

    const previousOverflow = document.body.style.overflow
    const handleKeyDown = (event: KeyboardEvent) => {
      if (event.key === 'Escape') onClose()
    }

    document.body.style.overflow = 'hidden'
    document.addEventListener('keydown', handleKeyDown)
    return () => {
      document.body.style.overflow = previousOverflow
      document.removeEventListener('keydown', handleKeyDown)
    }
  }, [open, onClose])

  if (!open) return null

  return (
    <div
      className="fixed inset-0 z-50 overflow-y-auto bg-[#0b2d4d]/25 p-3 backdrop-blur-md sm:p-6 lg:p-10"
      onMouseDown={(event) => {
        if (event.target === event.currentTarget) onClose()
      }}
      role="presentation"
    >
      <div
        aria-labelledby="privacy-policy-title"
        aria-modal="true"
        className="privacy-modal-panel mx-auto flex h-[calc(100vh-1.5rem)] w-full max-w-6xl flex-col overflow-hidden rounded-[1.75rem] border border-white/80 bg-white shadow-[0_28px_90px_rgba(8,50,82,0.24)] sm:h-[calc(100vh-3rem)] lg:h-[calc(100vh-5rem)]"
        role="dialog"
        onMouseDown={(event) => event.stopPropagation()}
      >
        <div className="flex items-center justify-between border-b border-[#e5eff6] px-5 py-4 sm:px-8">
          <div className="flex items-center gap-2 text-xs font-semibold text-[#4c718d]">
            <span className="grid size-7 place-items-center rounded-lg bg-[#eaf7ff] text-[#0d83cf]"><ShieldCheck className="size-4" /></span>
            HealthLens privacy
          </div>
          <button
            aria-label="Close privacy policy dialog"
            className="grid size-9 place-items-center rounded-full border border-[#e2edf4] text-[#5b7890] transition-colors hover:bg-[#f1f8fc] hover:text-[#0d66c9] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#67b8e3]"
            onClick={onClose}
            type="button"
          >
            <X className="size-4" />
          </button>
        </div>
        <div className="grid min-h-0 flex-1 overflow-y-auto lg:grid-cols-[0.86fr_1.14fr] lg:overflow-hidden">
          <div className="flex flex-col bg-[#f3faff] p-6 sm:p-10 lg:overflow-hidden lg:p-14">
            <p className="eyebrow">Transparent by design</p>
            <h1 id="privacy-policy-title" className="mt-4 font-display text-4xl font-semibold leading-[1.02] tracking-[-0.07em] text-[#0d2f4d] sm:text-5xl">
              Privacy Policy
            </h1>
            <p className="mt-5 max-w-md text-sm leading-7 text-[#66849b]">
              HealthLens is an academic prototype. This operational notice describes the current design and must be reviewed against the actual deployment and applicable law before public use with real health reports.
            </p>
            <p className="mt-4 text-xs font-semibold text-[#8ba1b1]">Last Updated: November 2026</p>
            <div className="mt-10 rounded-2xl border border-[#dceef8] bg-white/80 p-5">
              <p className="text-sm font-semibold text-[#163651]">Have questions about your privacy?</p>
              <p className="mt-2 text-xs leading-5 text-[#7b91a5]">We welcome questions and feedback about how HealthLens handles information.</p>
              <a className="mt-4 inline-flex items-center gap-2 text-sm font-semibold text-[#0d72c3] hover:text-[#084f91] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#67b8e3]" href="mailto:sp.saksham2004@gmail.com">
                <Mail className="size-4" />
                sp.saksham2004@gmail.com
              </a>
              <button className="mt-4 block text-xs font-semibold text-[#54718d] underline decoration-[#9ccfe9] underline-offset-4 hover:text-[#0d66c9] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#67b8e3]" onClick={onContact} type="button">
                Contact Us
              </button>
            </div>
          </div>
          <article className="min-w-0 bg-white p-6 sm:p-10 lg:min-h-0 lg:overflow-y-auto lg:p-14">
            <PolicySection title="1. Introduction">
              <p>Welcome to HealthLens.</p>
              <p>HealthLens is an AI-assisted laboratory report understanding platform designed to help users view and understand information present in their laboratory reports.</p>
              <p>We respect your privacy and aim to handle personal information responsibly. This Privacy Policy explains what information may be processed when you use our platform and how it is intended to be handled.</p>
            </PolicySection>
            <PolicySection title="2. Information We May Process">
              <p>Depending on the features available in the current version, HealthLens may process:</p>
              <PolicyList items={['Your name and email address for a local account.', 'Laboratory reports submitted to the local FastAPI service for processing.', 'Extracted laboratory parameters, analysis results, upload metadata, and consent version saved in the local SQLite database.']} />
              <p>Laboratory reports may contain sensitive personal and health-related information. Users should upload only reports they are authorized to share.</p>
            </PolicySection>
            <PolicySection title="3. How We Use Information">
              <p>Information processed through HealthLens may be used to:</p>
              <PolicyList items={['Extract information from laboratory reports.', 'Display laboratory parameters and their reference ranges.', 'Identify values marked as low, normal, or high where supported.', 'Present informational observations about report values.', 'Display historical trends where supported.', 'Improve the functionality and reliability of the platform.']} />
              <p>HealthLens must not present informational observations as medical diagnoses.</p>
            </PolicySection>
            <PolicySection title="4. Laboratory Reports and Health Information">
              <p>Laboratory reports can contain sensitive personal information.</p>
              <p>Users should be aware of the information contained in a report before uploading it.</p>
              <p>HealthLens is an informational tool and does not replace professional medical advice, diagnosis, or treatment.</p>
              <p>Users should consult qualified healthcare professionals when interpreting medical results or making healthcare decisions.</p>
            </PolicySection>
            <PolicySection title="5. Data Storage and Security">
              <p>The backend stores account details and report metadata/results in <code>backend/data/healthlens.sqlite3</code> on this computer. Passwords are stored as salted PBKDF2 hashes. Report records are scoped to the signed-in local account, and users can delete individual saved reports from the dashboard.</p>
              <p>Uploaded source files and intermediate processing files are held on the backend's temporary local storage. Successful analysis removes the source; failed analysis may retain it for retry until the backend process stops. This is not shared object storage and is not suitable for multi-instance deployment.</p>
              <p>The SQLite database is not encrypted at rest and remains on the local computer. HealthLens does not claim medical-record security or legal compliance certification. Do not use real patient reports.</p>
            </PolicySection>
            <PolicySection title="6. Sharing of Information">
              <p>In local mode, account authentication and report analysis run on this computer. The website does not send account or report data to a cloud database.</p>
            </PolicySection>
            <PolicySection title="7. Data Retention and Deletion">
              <p>Saved report records remain in the local database until deleted by the user. The dashboard provides deletion for individual reports; account-wide deletion is not yet available in the app.</p>
              <p>Temporary source files are removed after successful analysis. Failed reports may retain the source file temporarily to allow a retry and are not preserved across backend process restarts.</p>
            </PolicySection>
            <PolicySection title="8. Children&apos;s Privacy">
              <p>HealthLens is not specifically designed for children.</p>
              <p>If a user is under the applicable age of digital consent, they should use the platform with appropriate parental or guardian involvement.</p>
            </PolicySection>
            <PolicySection title="9. Changes to This Privacy Policy">
              <p>This Privacy Policy may be updated as HealthLens evolves and introduces additional features.</p>
              <p>Any significant changes should be reflected on this page along with an updated revision date.</p>
            </PolicySection>
            <PolicySection title="10. Contact Us">
              <p>For questions, concerns, or privacy-related enquiries, contact us:</p>
              <p><strong>Email:</strong>{' '}<a className="font-semibold text-[#0d72c3] hover:text-[#084f91]" href="mailto:sp.saksham2004@gmail.com">sp.saksham2004@gmail.com</a></p>
              <p>We welcome feedback and will make reasonable efforts to respond to enquiries.</p>
            </PolicySection>
          </article>
        </div>
      </div>
    </div>
  )
}

function PolicySection({ children, title }: { children: React.ReactNode; title: string }) {
  return <section className="border-b border-[#edf3f7] py-6 first:pt-0 last:border-b-0"><h2 className="font-display text-lg font-semibold tracking-[-0.04em] text-[#163651]">{title}</h2><div className="mt-3 space-y-3 text-sm leading-7 text-[#6d8499]">{children}</div></section>
}

function PolicyList({ items }: { items: string[] }) {
  return <ul className="list-disc space-y-1.5 pl-5">{items.map((item) => <li key={item}>{item}</li>)}</ul>
}
