'use client'

import { useMemo } from 'react'
import { usePathname, useRouter, useSearchParams } from 'next/navigation'
import { FilterX } from 'lucide-react'
import { useFibers } from '@/lib/api/hooks'
import { EVENT_LABEL, LEVEL_LABEL, LEVEL_PRIORITY, METHOD_LABEL } from '@/lib/labels'
import { parseDate } from '@/lib/formatters'
import { PageHeader, Panel } from '@/components/shared/panel'
import { EmptyState, ErrorState, FIRST_LOAD_HINT, SignalLoader } from '@/components/shared/states'
import { Pagination, SearchField, SelectField } from '@/components/shared/controls'
import { FiberList } from './fiber-list'
import { RISK_LEVELS, RISK_METHODS, type Fiber } from '@/types/api'

const PAGE_SIZE = 25

type LevelFilter = 'all' | 'attention' | (typeof RISK_LEVELS)[number]
type MethodFilter = 'all' | (typeof RISK_METHODS)[number]
type SortKey = 'priority' | 'id' | 'score' | 'loss' | 'date'

const LEVEL_OPTIONS: Array<{ value: LevelFilter; label: string }> = [
  { value: 'all', label: 'Todos os níveis' },
  { value: 'attention', label: 'Requerem atenção' },
  ...RISK_LEVELS.map((level) => ({ value: level, label: LEVEL_LABEL[level] })),
]

const METHOD_OPTIONS: Array<{ value: MethodFilter; label: string }> = [
  { value: 'all', label: 'Todos os métodos' },
  ...RISK_METHODS.map((method) => ({ value: method, label: METHOD_LABEL[method] })),
]

const SORT_OPTIONS: Array<{ value: SortKey; label: string }> = [
  { value: 'priority', label: 'Prioridade' },
  { value: 'id', label: 'Identificador' },
  { value: 'score', label: 'Pontuação de risco' },
  { value: 'loss', label: 'Perda do pior evento' },
  { value: 'date', label: 'Última medição' },
]

const desc = (a: number | null, b: number | null) => (b ?? -Infinity) - (a ?? -Infinity)

function sortFibers(fibers: Fiber[], sort: SortKey) {
  const list = [...fibers]
  switch (sort) {
    case 'id':
      return list.sort((a, b) => a.id.localeCompare(b.id, 'pt', { numeric: true }))
    case 'score':
      return list.sort((a, b) => desc(a.score, b.score))
    case 'loss':
      return list.sort((a, b) => desc(a.maxEventLossDb, b.maxEventLossDb))
    case 'date':
      return list.sort((a, b) => desc(parseDate(a.lastMeasurement)?.getTime() ?? null, parseDate(b.lastMeasurement)?.getTime() ?? null))
    default:
      return list.sort((a, b) => {
        const byLevel = (a.level ? LEVEL_PRIORITY[a.level] : 9) - (b.level ? LEVEL_PRIORITY[b.level] : 9)
        return byLevel !== 0 ? byLevel : desc(a.score, b.score)
      })
  }
}

function pickParam<T extends string>(value: string | null, options: Array<{ value: T }>, fallback: T): T {
  return options.some((o) => o.value === value) ? (value as T) : fallback
}

export function FiberInventory() {
  const router = useRouter()
  const pathname = usePathname()
  const params = useSearchParams()
  const { data, error, isLoading, mutate } = useFibers()

  const query = params.get('q') ?? ''
  const level = pickParam(params.get('level'), LEVEL_OPTIONS, 'all')
  const method = pickParam(params.get('method'), METHOD_OPTIONS, 'all')
  const sort = pickParam(params.get('sort'), SORT_OPTIONS, 'priority')

  const eventOptions = useMemo(() => {
    const present = new Set((data?.fibers ?? []).map((f) => f.eventType).filter((e): e is string => !!e))
    return [
      { value: 'all', label: 'Todos os eventos' },
      ...[...present].sort().map((event) => ({ value: event, label: EVENT_LABEL[event] ?? event })),
    ]
  }, [data])
  const event = eventOptions.some((o) => o.value === params.get('event')) ? params.get('event')! : 'all'

  function update(next: Record<string, string | null>) {
    const search = new URLSearchParams(params.toString())
    for (const [key, value] of Object.entries(next)) {
      if (!value || value === 'all' || (key === 'sort' && value === 'priority') || (key === 'page' && value === '1')) search.delete(key)
      else search.set(key, value)
    }
    if (!('page' in next)) search.delete('page')
    const qs = search.toString()
    router.replace(qs ? `${pathname}?${qs}` : pathname, { scroll: false })
  }

  const filtered = useMemo(() => {
    if (!data) return []
    const q = query.trim().toLowerCase()
    return sortFibers(
      data.fibers.filter((f) => {
        if (q && !f.id.toLowerCase().includes(q)) return false
        if (level === 'attention' && !(f.level === 'failed' || f.level === 'high' || f.level === 'medium')) return false
        if (level !== 'all' && level !== 'attention' && f.level !== level) return false
        if (method !== 'all' && f.method !== method) return false
        if (event !== 'all' && f.eventType !== event) return false
        return true
      }),
      sort,
    )
  }, [data, query, level, method, event, sort])

  const pageCount = Math.max(1, Math.ceil(filtered.length / PAGE_SIZE))
  const page = Math.min(Math.max(1, Number(params.get('page')) || 1), pageCount)
  const rows = filtered.slice((page - 1) * PAGE_SIZE, page * PAGE_SIZE)
  const hasFilters = !!query || level !== 'all' || method !== 'all' || event !== 'all'
  const clear = () => router.replace(pathname, { scroll: false })

  return (
    <>
      <PageHeader
        eyebrow="Inventário"
        title="Fibras ópticas"
        description="Todas as fibras monitorizadas, com a classificação de risco, o método de avaliação e a última medição OTDR fornecidos pela API."
      />

      <Panel
        title={data ? `${filtered.length.toLocaleString('pt-AO')} de ${data.fibers.length.toLocaleString('pt-AO')} fibras` : 'Fibras'}
        description="Pesquise por identificador e combine filtros para isolar as fibras relevantes."
        action={
          hasFilters ? (
            <button
              type="button"
              onClick={clear}
              className="inline-flex h-8 shrink-0 items-center gap-1.5 rounded-md border border-border px-2.5 text-xs font-medium text-muted-foreground transition-colors hover:border-primary/40 hover:text-primary"
            >
              <FilterX className="size-3.5" aria-hidden />
              Limpar
            </button>
          ) : undefined
        }
      >
        <div className="grid grid-cols-1 gap-3 border-b border-border/70 p-4 sm:grid-cols-2 sm:p-5 lg:grid-cols-[minmax(0,1.4fr)_repeat(4,minmax(0,1fr))] lg:items-end">
          <label className="flex flex-col gap-1 sm:col-span-2 lg:col-span-1">
            <span className="font-mono text-[10px] uppercase tracking-wider text-muted-foreground" aria-hidden>Pesquisa</span>
            <SearchField value={query} onChange={(v) => update({ q: v })} placeholder="Identificador, ex. F057" label="Pesquisar por identificador da fibra" />
          </label>
          <SelectField label="Nível de risco" value={level} onChange={(v) => update({ level: v })} options={LEVEL_OPTIONS} />
          <SelectField label="Método" value={method} onChange={(v) => update({ method: v })} options={METHOD_OPTIONS} />
          <SelectField label="Tipo de evento" value={event} onChange={(v) => update({ event: v })} options={eventOptions} />
          <SelectField label="Ordenar por" value={sort} onChange={(v) => update({ sort: v })} options={SORT_OPTIONS} />
        </div>

        {error && !data ? (
          <ErrorState error={error} onRetry={() => mutate()} title="Não foi possível carregar as fibras" />
        ) : isLoading && !data ? (
          <SignalLoader label="A carregar o inventário de fibras" hint={FIRST_LOAD_HINT} />
        ) : rows.length === 0 ? (
          <EmptyState
            title="Nenhuma fibra corresponde aos critérios"
            description={hasFilters ? 'Ajuste a pesquisa ou os filtros para ver mais resultados.' : 'A API não devolveu nenhuma fibra.'}
          >
            {hasFilters && (
              <button type="button" onClick={clear} className="mt-1 text-xs font-medium text-primary hover:underline">
                Limpar filtros
              </button>
            )}
          </EmptyState>
        ) : (
          <>
            <FiberList fibers={rows} detailed />
            {filtered.length > PAGE_SIZE && (
              <Pagination
                page={page}
                pageCount={pageCount}
                onChange={(p) => update({ page: String(p) })}
                total={filtered.length}
                from={(page - 1) * PAGE_SIZE + 1}
                to={Math.min(page * PAGE_SIZE, filtered.length)}
              />
            )}
          </>
        )}
      </Panel>
    </>
  )
}
