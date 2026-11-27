'use client'

import { useRouter } from 'next/navigation'
import { ContactModal } from '@/components/contact-modal'

export default function ContactPage() {
  const router = useRouter()

  return (
    <main className="min-h-screen bg-[#f5f9ff]">
      <ContactModal open onClose={() => router.push('/')} />
    </main>
  )
}