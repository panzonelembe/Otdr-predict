import Link from 'next/link'
import { ArrowRight } from 'lucide-react'
import { Panel } from '@/components/shared/panel'
import { EmptyState, Skeleton } from '@/components/shared/states'
import { FiberList } from '@/components/fibers/fiber-list'
import { LEVEL_PRIORITY } from '@/lib/labels'
import type { Fiber } from '@/types/api'

export function prioritizeFibers(fibers: Fiber[]) {
  return fibers
    .filter((f) => f.level === 'failed' || f.level === 'high' || f.level === 'medium')
    .sort((a, b) => {
      const byLevel = LEVEL_PRIORITY[a.level!] - LEVEL_PRIORITY[b.level!]
      if (byLevel !== 0) return byLevel
      return (b.score ?? -Infinity) - (a.score ?? -Infinity)
    })
}

export function AttentionTable({ fibers, loading }: { fibers: Fiber[] | undefined; loading: boolean }) {
  const priority = fibers ? prioritizeFibers(fibers) : []
  const rows = priority.slice(0, 8)

  return (
    <Panel
      title="Fibras que requerem atenção"
      description={fibers ? `${priority.length} fibras com falha confirmada, risco elevado ou médio` : 'Falhas primeiro, depois risco elevado e médio'}
      action={
        <Link href="/fibers?level=attention" className="inline-flex shrink-0 items-center gap-1 text-xs font-medium text-primary hover:underline">
          Ver todas <ArrowRight className="size-3" aria-hidden />
        </Link>
      }
    >
      {loading && !fibers ? (
        <div className="space-y-2 p-5">
          {Array.from({ length: 5 }).map((_, i) => (
            <Skeleton key={i} className="h-10 w-full" />
          ))}
        </div>
      ) : rows.length === 0 ? (
        <EmptyState title="Nenhuma fibra requer atenção" description="Nenhuma fibra está classificada com falha confirmada, risco elevado ou médio." />
      ) : (
        <FiberList fibers={rows} />
      )}
    </Panel>
  )
}
