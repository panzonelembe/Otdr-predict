'use client'

import { useMemo, useState } from 'react'
import Link from 'next/link'
import { ChevronRight, FilterX } from 'lucide-react'
import { useAlerts } from '@/lib/api/hooks'
import { ALERT_TYPE_LABEL, METHOD_LABEL, SEVERITY_LABEL, alertPriority, alertTypeLabel } from '@/lib/labels'
import { formatDate, parseDate } from '@/lib/formatters'
import { PageHeader, Panel } from '@/components/shared/panel'
import { MethodBadge, SeverityBadge } from '@/components/shared/badges'
import { EmptyState, ErrorState, FIRST_LOAD_HINT, SignalLoader, Skeleton } from '@/components/shared/states'
import { SearchField, SelectField } from '@/components/shared/controls'
import { AlertIcon, ALERT_ICON } from '@/components/dashboard/alerts-preview'
import { cn } from '@/lib/utils'
import { ALERT_SEVERITIES, ALERT_TYPES, RISK_METHODS, type Alert, type AlertType } from '@/types/api'

type TypeFilter = 'all' | AlertType
type SeverityFilter = 'all' | (typeof ALERT_SEVERITIES)[number]
type MethodFilter = 'all' | (typeof RISK_METHODS)[number]
type SortKey = 'priority' | 'date'

const TYPE_OPTIONS = [{ value: 'all' as TypeFilter, label: 'Todos os tipos' }, ...ALERT_TYPES.map((t) => ({ value: t as TypeFilter, label: ALERT_TYPE_LABEL[t] }))]
const SEVERITY_OPTIONS = [{ value: 'all' as SeverityFilter, label: 'Todas as gravidades' }, ...ALERT_SEVERITIES.map((s) => ({ value: s as SeverityFilter, label: SEVERITY_LABEL[s] }))]
const METHOD_OPTIONS = [{ value: 'all' as MethodFilter, label: 'Todos os métodos' }, ...RISK_METHODS.map((m) => ({ value: m as MethodFilter, label: METHOD_LABEL[m] }))]
const SORT_OPTIONS: Array<{ value: SortKey; label: string }> = [
  { value: 'priority', label: 'Prioridade' },
  { value: 'date', label: 'Mais recentes' },
]

const SUMMARY: Array<{ type: AlertType; label: string }> = [
  { type: 'failure', label: 'Falhas recentes' },
  { type: 'high_risk', label: 'Risco elevado' },
  { type: 'medium_risk', label: 'Risco médio' },
  { type: 'tapping', label: 'Possíveis escutas' },
]

function AlertRow({ alert }: { alert: Alert }) {
  const body = (
    <>
      <AlertIcon type={alert.type} />
      <div className="min-w-0 flex-1">
        <div className="flex flex-wrap items-center gap-x-2 gap-y-1">
          <span className="font-mono text-sm font-semibold">{alert.fiberId ?? 'Fibra desconhecida'}</span>
          <span className="text-sm text-muted-foreground">{alertTypeLabel(alert)}</span>
        </div>
        <div className="mt-1.5 flex flex-wrap items-center gap-1.5">
          <SeverityBadge severity={alert.severity} raw={alert.rawSeverity} />
          {alert.method && <MethodBadge method={alert.method} />}
          {alert.date && <span className="text-xs text-muted-foreground tabular">{formatDate(alert.date)}</span>}
        </div>
        {alert.reason && <p className="mt-2 text-pretty text-xs leading-relaxed text-muted-foreground">{alert.reason}</p>}
      </div>
      {alert.fiberId && <ChevronRight className="mt-1 size-4 shrink-0 text-muted-foreground transition-transform group-hover:translate-x-0.5" aria-hidden />}
    </>
  )
  return alert.fiberId ? (
    <Link href={`/fibers/${encodeURIComponent(alert.fiberId)}`} className="group flex items-start gap-3 px-4 py-4 transition-colors hover:bg-elevated/40 sm:px-5">
      {body}
    </Link>
  ) : (
    <div className="flex items-start gap-3 px-4 py-4 sm:px-5">{body}</div>
  )
}

export function AlertCenter() {
  const { data, error, isLoading, mutate } = useAlerts()
  const [query, setQuery] = useState('')
  const [type, setType] = useState<TypeFilter>('all')
  const [severity, setSeverity] = useState<SeverityFilter>('all')
  const [method, setMethod] = useState<MethodFilter>('all')
  const [sort, setSort] = useState<SortKey>('priority')

  const counts = useMemo(() => {
    const result: Record<AlertType, number> = { failure: 0, high_risk: 0, medium_risk: 0, tapping: 0 }
    for (const alert of data ?? []) if (alert.type) result[alert.type]++
    return result
  }, [data])

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase()
    const list = (data ?? []).filter(
      (a) =>
        (!q || (a.fiberId ?? '').toLowerCase().includes(q)) &&
        (type === 'all' || a.type === type) &&
        (severity === 'all' || a.severity === severity) &&
        (method === 'all' || a.method === method),
    )
    return sort === 'date'
      ? list.sort((a, b) => (parseDate(b.date)?.getTime() ?? 0) - (parseDate(a.date)?.getTime() ?? 0))
      : list.sort((a, b) => alertPriority(a) - alertPriority(b))
  }, [data, query, type, severity, method, sort])

  const hasFilters = !!query || type !== 'all' || severity !== 'all' || method !== 'all'
  const clear = () => {
    setQuery('')
    setType('all')
    setSeverity('all')
    setMethod('all')
  }

  return (
    <>
      <PageHeader
        eyebrow="Operações"
        title="Centro de alertas"
        description="Eventos activos na janela recente de medição, ordenados por gravidade. Uma lista vazia não significa que nenhuma fibra tenha falhado historicamente."
      />

      <section aria-label="Resumo de alertas" className="grid grid-cols-2 gap-3 lg:grid-cols-4">
        {SUMMARY.map(({ type: t, label }) => {
          const Icon = ALERT_ICON[t].icon
          const selected = type === t
          return (
            <button
              key={t}
              type="button"
              aria-pressed={selected}
              onClick={() => setType(selected ? 'all' : t)}
              className={cn('surface-card flex flex-col gap-2 rounded-xl p-3.5 text-left transition-colors hover:border-primary/30 sm:p-4', selected && 'border-primary/50')}
            >
              <span className="flex items-center justify-between gap-2">
                <span className="truncate font-mono text-[10px] uppercase tracking-wider text-muted-foreground">{label}</span>
                <Icon className={cn('size-3.5 shrink-0', ALERT_ICON[t].tone.split(' ')[0])} aria-hidden />
              </span>
              {isLoading && !data ? (
                <Skeleton className="h-7 w-10" />
              ) : (
                <span className={cn('text-2xl font-semibold tabular', counts[t] > 0 && (t === 'failure' || t === 'tapping') ? ALERT_ICON[t].tone.split(' ')[0] : 'text-foreground')}>
                  {data ? counts[t] : '—'}
                </span>
              )}
            </button>
          )
        })}
      </section>

      <Panel
        title={data ? `${filtered.length} de ${data.length} alertas` : 'Alertas'}
        description={sort === 'priority' ? 'Ordenados por gravidade e tipo' : 'Ordenados por data'}
        action={
          hasFilters ? (
            <button type="button" onClick={clear} className="inline-flex h-8 shrink-0 items-center gap-1.5 rounded-md border border-border px-2.5 text-xs font-medium text-muted-foreground transition-colors hover:border-primary/40 hover:text-primary">
              <FilterX className="size-3.5" aria-hidden /> Limpar
            </button>
          ) : undefined
        }
      >
        <div className="grid grid-cols-1 gap-3 border-b border-border/70 p-4 sm:grid-cols-2 sm:p-5 lg:grid-cols-[minmax(0,1.4fr)_repeat(4,minmax(0,1fr))] lg:items-end">
          <label className="flex flex-col gap-1 sm:col-span-2 lg:col-span-1">
            <span className="font-mono text-[10px] uppercase tracking-wider text-muted-foreground" aria-hidden>Pesquisa</span>
            <SearchField value={query} onChange={setQuery} placeholder="Identificador da fibra" label="Pesquisar alertas por fibra" />
          </label>
          <SelectField label="Tipo" value={type} onChange={setType} options={TYPE_OPTIONS} />
          <SelectField label="Gravidade" value={severity} onChange={setSeverity} options={SEVERITY_OPTIONS} />
          <SelectField label="Método" value={method} onChange={setMethod} options={METHOD_OPTIONS} />
          <SelectField label="Ordenar por" value={sort} onChange={setSort} options={SORT_OPTIONS} />
        </div>

        {error && !data ? (
          <ErrorState error={error} onRetry={() => mutate()} title="Não foi possível carregar os alertas" />
        ) : isLoading && !data ? (
          <SignalLoader label="A carregar alertas" hint={FIRST_LOAD_HINT} />
        ) : filtered.length === 0 ? (
          <EmptyState
            title={hasFilters ? 'Nenhum alerta corresponde aos critérios' : 'Sem alertas activos'}
            description={hasFilters ? 'Ajuste a pesquisa ou os filtros.' : 'Não existem eventos activos na janela recente de medição.'}
          />
        ) : (
          <ul className="divide-y divide-border/60">
            {filtered.map((alert) => (
              <li key={alert.key}><AlertRow alert={alert} /></li>
            ))}
          </ul>
        )}
      </Panel>
    </>
  )
}
