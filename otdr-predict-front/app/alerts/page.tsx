import type { Metadata } from 'next'
import { AlertCenter } from '@/components/alerts/alert-center'

export const metadata: Metadata = { title: 'Alertas' }

export default function AlertsPage() {
  return <AlertCenter />
}
