import type { Metadata } from 'next'
import { FiberDetail } from '@/components/fiber-detail/fiber-detail'

export async function generateMetadata({ params }: { params: Promise<{ id: string }> }): Promise<Metadata> {
  const { id } = await params
  return { title: `Fibra ${decodeURIComponent(id)}` }
}

export default async function FiberPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params
  return <FiberDetail id={decodeURIComponent(id)} />
}
