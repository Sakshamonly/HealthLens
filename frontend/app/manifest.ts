import type { MetadataRoute } from 'next'

export default function manifest(): MetadataRoute.Manifest {
  return {
    name: 'HealthLens',
    short_name: 'HealthLens',
    description: 'Understand your laboratory reports with clear, informational summaries.',
    start_url: '/',
    display: 'standalone',
    background_color: '#F5F9FF',
    theme_color: '#3182CE',
    icons: [{ src: '/icon.svg', sizes: 'any', type: 'image/svg+xml', purpose: 'any' }],
  }
}
