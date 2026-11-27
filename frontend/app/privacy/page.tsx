'use client'

import { useRouter } from 'next/navigation'
import { PrivacyPolicyModal } from '@/components/privacy-policy-modal'

export default function PrivacyPage() {
  const router = useRouter()

  return (
    <PrivacyPolicyModal
      open
      onClose={() => router.push('/')}
      onContact={() => router.push('/contact')}
    />
  )
}
