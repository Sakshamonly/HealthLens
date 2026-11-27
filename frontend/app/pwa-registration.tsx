'use client'

import { useEffect } from 'react'

export function PwaRegistration() {
  useEffect(() => {
    if (process.env.NODE_ENV === 'production' && 'serviceWorker' in navigator) {
      navigator.serviceWorker.register('/sw.js').catch(() => {
        console.warn('HealthLens offline support could not be registered.')
      })
    }
  }, [])

  return null
}
