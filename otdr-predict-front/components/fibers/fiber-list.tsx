import Link from 'next/link'
import { ChevronRight } from 'lucide-react'
import { EventLabel, MethodBadge, StatusBadge } from '@/components/shared/badges'
import { RiskValue } from '@/components/shared/risk-value'
import { formatDate, formatWithUnit } from '@/lib/formatters'
import type { Fiber } from '@/types/api'

const fiberHref = (id: string) => `/fibers/${encodeURIComponent(id)}`

export function FiberList({ fibers, detailed = false }: { fibers: Fiber[]; detailed?: boolean }) {
  return (
    <>
      <ul className="divide-y divide-border/60 md:hidden">
        {fibers.map((fiber) => (
          <li key={fiber.id}>
            <Link href={fiberHref(fiber.id)} className="flex items-start gap-3 px-4 py-3.5 transition-colors active:bg-elevated/50">
              <div className="flex min-w-0 flex-1 flex-col gap-2">
                <div className="flex items-center justify-between gap-2">
                  <span className="font-mono text-sm font-semibold">{fiber.id}</span>
                  <RiskValue score={fiber.score} method={fiber.method} level={fiber.level} />
                </div>
                <div className="flex flex-wrap items-center gap-1.5">
                  <StatusBadge level={fiber.level} raw={fiber.rawLevel} />
                  <MethodBadge method={fiber.method} raw={fiber.rawMethod} />
                </div>
                <div className="flex flex-wrap gap-x-3 gap-y-1 text-xs text-muted-foreground">
                  <EventLabel type={fiber.eventType} />
                  {detailed && (
                    <>
                      <span className="tabular">Pior evento: {formatWithUnit(fiber.maxEventLossDb, 'dB')}</span>
                      <span className="tabular">{formatDate(fiber.lastMeasurement)}</span>
                    </>
                  )}
                </div>
              </div>
              <ChevronRight className="mt-0.5 size-4 shrink-0 text-muted-foreground" aria-hidden />
            </Link>
          </li>
        ))}
      </ul>

      <div className="hidden overflow-x-auto md:block">
        <table className="w-full text-sm">
          <thead>
            <tr className="border-b border-border/70 text-left font-mono text-[10px] uppercase tracking-wider text-muted-foreground">
              <th scope="col" className="px-5 py-2.5 font-normal">Fibra</th>
              <th scope="col" className="px-3 py-2.5 font-normal">Estado</th>
              <th scope="col" className="px-3 py-2.5 font-normal">Evento dominante</th>
              {detailed && <th scope="col" className="px-3 py-2.5 text-right font-normal">Perda do pior evento</th>}
              {detailed && <th scope="col" className="hidden px-3 py-2.5 text-right font-normal xl:table-cell">Variação face à ref.</th>}
              <th scope="col" className="px-3 py-2.5 font-normal">Método</th>
              <th scope="col" className="px-3 py-2.5 text-right font-normal">Risco</th>
              {detailed && <th scope="col" className="hidden px-3 py-2.5 font-normal lg:table-cell">Última medição</th>}
              <th scope="col" className="w-10 px-5 py-2.5"><span className="sr-only">Abrir</span></th>
            </tr>
          </thead>
          <tbody>
            {fibers.map((fiber) => (
              <tr key={fiber.id} className="group border-b border-border/40 transition-colors last:border-0 hover:bg-elevated/40">
                <td className="px-5 py-2.5">
                  <Link href={fiberHref(fiber.id)} className="font-mono font-medium hover:text-primary">{fiber.id}</Link>
                </td>
                <td className="px-3 py-2.5"><StatusBadge level={fiber.level} raw={fiber.rawLevel} /></td>
                <td className="px-3 py-2.5 text-muted-foreground"><EventLabel type={fiber.eventType} /></td>
                {detailed && <td className="px-3 py-2.5 text-right font-mono tabular">{formatWithUnit(fiber.maxEventLossDb, 'dB')}</td>}
                {detailed && <td className="hidden px-3 py-2.5 text-right font-mono tabular text-muted-foreground xl:table-cell">{formatWithUnit(fiber.deltaLossDb, 'dB')}</td>}
                <td className="px-3 py-2.5"><MethodBadge method={fiber.method} raw={fiber.rawMethod} /></td>
                <td className="px-3 py-2.5 text-right"><RiskValue score={fiber.score} method={fiber.method} level={fiber.level} /></td>
                {detailed && <td className="hidden px-3 py-2.5 tabular text-muted-foreground lg:table-cell">{formatDate(fiber.lastMeasurement)}</td>}
                <td className="px-5 py-2.5 text-right">
                  <Link href={fiberHref(fiber.id)} aria-label={`Abrir fibra ${fiber.id}`} className="inline-flex text-muted-foreground hover:text-primary">
                    <ChevronRight className="size-4 transition-transform group-hover:translate-x-0.5" aria-hidden />
                  </Link>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </>
  )
}
