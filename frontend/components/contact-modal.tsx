'use client'

import { useEffect } from 'react'
import { Mail, X } from 'lucide-react'

type ContactModalProps = {
  open: boolean
  onClose: () => void
}

export function ContactModal({ open, onClose }: ContactModalProps) {
  useEffect(() => {
    if (!open) return

    const handleKeyDown = (event: KeyboardEvent) => {
      if (event.key === 'Escape') onClose()
    }

    document.addEventListener('keydown', handleKeyDown)
    return () => document.removeEventListener('keydown', handleKeyDown)
  }, [open, onClose])

  if (!open) return null

  return (
    <div
      className="fixed inset-0 z-50 flex items-end justify-end bg-[#102b47]/5 p-4 sm:p-6"
      onMouseDown={(event) => {
        if (event.target === event.currentTarget) onClose()
      }}
      role="presentation"
    >
      <div
        aria-labelledby="contact-modal-title"
        aria-modal="true"
        className="contact-modal-panel w-full max-w-md rounded-[1.5rem] border border-[#dcecf6] bg-white p-6 shadow-[0_24px_70px_rgba(16,65,105,0.2)] sm:p-7"
        role="dialog"
        onMouseDown={(event) => event.stopPropagation()}
      >
        <div className="flex items-start justify-between gap-4">
          <div>
            <p className="eyebrow">We&apos;re here for you</p>
            <h2 id="contact-modal-title" className="mt-2 font-display text-2xl font-semibold tracking-[-0.06em] text-[#12324f]">
              Get in Touch
            </h2>
          </div>
          <button
            aria-label="Close contact dialog"
            className="grid size-9 shrink-0 place-items-center rounded-full border border-[#e2edf4] text-[#5b7890] transition-colors hover:bg-[#f1f8fc] hover:text-[#0d66c9] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#67b8e3]"
            onClick={onClose}
            type="button"
          >
            <X className="size-4" />
          </button>
        </div>
        <p className="mt-3 text-sm leading-6 text-[#6d8499]">
          Have a question, need assistance, or want to share feedback? We&apos;d be happy to hear from you.
        </p>
        <div className="mt-6 grid gap-3">
          <ContactOption
            description="Questions, feedback, or general information"
            href="mailto:sp.saksham2004@gmail.com?subject=HealthLens%20General%20Enquiry"
            title="General Enquiries"
          />
          <ContactOption
            description="Help using HealthLens or understanding the prototype"
            href="mailto:sp.saksham2004@gmail.com?subject=HealthLens%20Support%20Request"
            title="Support & Assistance"
          />
        </div>
        <p className="mt-6 border-t border-[#edf3f7] pt-5 text-xs leading-5 text-[#8499aa]">
          We&apos;re always happy to help you make better sense of your laboratory reports.
        </p>
      </div>
    </div>
  )
}

function ContactOption({ description, href, title }: { description: string; href: string; title: string }) {
  return (
    <div className="rounded-xl border border-[#e5f0f6] bg-[#f8fcff] p-4">
      <p className="text-sm font-semibold text-[#163651]">{title}</p>
      <p className="mt-1 text-xs leading-5 text-[#7b91a5]">{description}</p>
      <a className="mt-3 inline-flex items-center gap-2 text-sm font-semibold text-[#0d72c3] hover:text-[#084f91] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#67b8e3]" href={href}>
        <Mail className="size-4" />
        sp.saksham2004@gmail.com
      </a>
    </div>
  )
}
