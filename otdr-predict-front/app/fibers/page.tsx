import type { Metadata } from 'next'
import { Suspense } from 'react'
import { FiberInventory } from '@/components/fibers/fiber-inventory'
import { SignalLoader } from '@/components/shared/states'

export const metadata: Metadata = { title: 'Fibras ópticas' }

export default function FibersPage() {
  return (
    <Suspense fallback={<SignalLoader label="A preparar o inventário" />}>
      <FiberInventory />
    </Suspense>
  )
}
