'use client'

import { useState } from 'react'
import Link from 'next/link'
import { ArrowLeft, Info, ShieldAlert } from 'lucide-react'
import { useFibers, useMeasurements, useRisk } from '@/lib/api/hooks'
import { ApiError } from '@/lib/api/client'
import { eventLabel } from '@/lib/labels'
import { UNAVAILABLE, formatDate, formatInteger, formatScore, formatWithUnit, humanizeKey, parseDate, unitForKey, formatNumber } from '@/lib/formatters'
import { Panel } from '@/components/shared/panel'
import { EventLabel, MethodBadge, StatusBadge } from '@/components/shared/badges'
import { EmptyState, ErrorState, FIRST_LOAD_HINT, SignalLoader, Skeleton } from '@/components/shared/states'
import { cn } from '@/lib/utils'
import { LossChart } from './loss-chart'
import type { Measurement, RiskMetric } from '@/types/api'

const HISTORY_PREVIEW = 12

function MetricTile({ label, value, emphasis }: { label: string; value: string; emphasis?: string }) {
  return (
    <div className="flex min-w-0 flex-col gap-1 bg-card px-4 py-3.5">
      <dt className="truncate font-mono text-[10px] uppercase tracking-wider text-muted-foreground">{label}</dt>
      <dd className={cn('truncate font-mono text-base font-medium tabular', value === UNAVAILABLE && 'text-muted-foreground', emphasis)}>{value}</dd>
    </div>
  )
}

function formatMetric(metric: RiskMetric) {
  if (typeof metric.value === 'boolean') return metric.value ? 'Sim' : 'Não'
  if (typeof metric.value === 'string') return /^\d{4}-\d{2}-\d{2}/.test(metric.value) ? formatDate(metric.value) : eventLabel(metric.value) ?? metric.value
  const unit = unitForKey(metric.key)
  const digits = Number.isInteger(metric.value) ? 0 : /day/i.test(metric.key) && !/per_day/i.test(metric.key) ? 0 : 3
  return unit ? `${formatNumber(metric.value, digits)} ${unit}` : formatNumber(metric.value, digits)
}

export function FiberDetail({ id }: { id: string }) {
  const fibers = useFibers()
  const risk = useRisk(id)
  const measurements = useMeasurements(id)
  const [showAll, setShowAll] = useState(false)

  const summary = fibers.data?.fibers.find((f) => f.id === id)
  const level = risk.data?.level ?? summary?.level ?? null
  const method = risk.data?.method ?? summary?.method ?? null
  const score = risk.data?.score ?? summary?.score ?? null
  const isFailed = level === 'failed'
  const formattedScore = formatScore(score, method, level)

  const notFound = risk.error instanceof ApiError && risk.error.status === 404 && fibers.data && !summary
  const sorted: Measurement[] = measurements.data
    ? [...measurements.data].sort((a, b) => (parseDate(b.date)?.getTime() ?? 0) - (parseDate(a.date)?.getTime() ?? 0))
    : []
  const latest = sorted[0]
  const history = showAll ? sorted : sorted.slice(0, HISTORY_PREVIEW)

  const metrics = (risk.data?.metrics ?? []).filter((m) => !(isFailed && /days?_to_failure|days_left|eta/i.test(m.key)))
  const tapping = (latest?.eventType ?? summary?.eventType) === 'fiber_tapping'

  if (notFound) {
    return (
      <div className="surface-card rounded-xl">
        <EmptyState title={`Fibra ${id} não encontrada`} description="O identificador não existe no conjunto de dados devolvido pela API.">
          <Link href="/fibers" className="text-xs font-medium text-primary hover:underline">Voltar ao inventário</Link>
        </EmptyState>
      </div>
    )
  }

  return (
    <>
      <header className="flex flex-col gap-4">
        <Link href="/fibers" className="inline-flex w-fit items-center gap-1.5 text-xs text-muted-foreground hover:text-primary">
          <ArrowLeft className="size-3.5" aria-hidden /> Fibras ópticas
        </Link>
        <div className="flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
          <div className="min-w-0">
            <p className="font-mono text-[11px] uppercase tracking-[0.18em] text-primary">Detalhes da fibra</p>
            <h1 className="mt-2 font-mono text-3xl font-semibold tracking-tight">{id}</h1>
            <div className="mt-3 flex flex-wrap items-center gap-2">
              {level || summary ? <StatusBadge level={level} raw={risk.data?.rawLevel ?? summary?.rawLevel} /> : <Skeleton className="h-6 w-24" />}
              {method && <MethodBadge method={method} raw={risk.data?.rawMethod} />}
            </div>
          </div>
          <div className={cn('surface-card flex flex-col rounded-lg px-4 py-3 sm:items-end', isFailed && 'border-risk-failed/40')}>
            <span className="font-mono text-[10px] uppercase tracking-wider text-muted-foreground">
              {formattedScore.kind === 'probability' ? 'Probabilidade de falha · 7 dias' : formattedScore.kind === 'index' ? 'Índice de risco (regras)' : formattedScore.kind === 'observed' ? 'Estado observado' : 'Pontuação'}
            </span>
            <span className={cn('mt-1 font-mono text-2xl font-semibold tabular', isFailed ? 'text-risk-failed' : formattedScore.kind === 'unavailable' && 'text-muted-foreground')}>
              {risk.isLoading && !risk.data && !summary ? '…' : formattedScore.value}
            </span>
          </div>
        </div>
      </header>

      {isFailed && (
        <div role="note" className="flex items-start gap-3 rounded-lg border border-risk-failed/30 bg-risk-failed/[0.06] px-4 py-3 text-xs leading-relaxed">
          <Info className="mt-0.5 size-4 shrink-0 text-risk-failed" aria-hidden />
          <p className="text-pretty text-muted-foreground">
            <span className="font-semibold text-foreground">Falha confirmada pelos dados.</span> Este é um estado observado, não uma previsão: não se apresenta qualquer estimativa de dias até à falha.
          </p>
        </div>
      )}
      {tapping && (
        <div role="note" className="flex items-start gap-3 rounded-lg border border-violet/30 bg-violet/[0.06] px-4 py-3 text-xs leading-relaxed">
          <ShieldAlert className="mt-0.5 size-4 shrink-0 text-violet" aria-hidden />
          <p className="text-pretty text-muted-foreground">
            <span className="font-semibold text-foreground">Possível escuta da fibra.</span> Evento tratado como relevante para a segurança, e não como degradação física.
          </p>
        </div>
      )}

      <Panel title="Última medição" description={latest ? `Registada em ${formatDate(latest.date)}` : 'Valores mais recentes do traço OTDR'}>
        {measurements.isLoading && !measurements.data ? (
          <div className="grid grid-cols-2 gap-px p-px sm:grid-cols-4">
            {Array.from({ length: 8 }).map((_, i) => <Skeleton key={i} className="h-16 rounded-none" />)}
          </div>
        ) : latest ? (
          <dl className="grid grid-cols-2 gap-px overflow-hidden rounded-b-xl bg-border/50 sm:grid-cols-4">
            <MetricTile label="Perda total" value={formatWithUnit(latest.totalLossDb, 'dB', 3)} />
            <MetricTile label="Pior evento" value={formatWithUnit(latest.maxEventLossDb, 'dB', 3)} emphasis={risk.data?.failLossDb != null && (latest.maxEventLossDb ?? 0) >= risk.data.failLossDb ? 'text-risk-failed' : undefined} />
            <MetricTile label="Variação vs ref." value={formatWithUnit(latest.deltaLossDb, 'dB', 3)} />
            <MetricTile label="Posição do evento" value={formatWithUnit(latest.eventPositionM, 'm', 0)} />
            <MetricTile label="Reflectância máx." value={formatWithUnit(latest.maxReflectanceDb, 'dB', 1)} />
            <MetricTile label="SNR" value={formatWithUnit(latest.snrDb, 'dB', 1)} />
            <MetricTile label="N.º de eventos" value={formatInteger(latest.nEvents)} />
            <MetricTile label="Pulso" value={formatWithUnit(latest.pulseNs, 'ns', 0)} />
          </dl>
        ) : (
          <div className="flex flex-col gap-3 p-5 text-sm">
            <div className="flex flex-wrap gap-x-6 gap-y-2">
              <span className="text-muted-foreground">Evento dominante: <EventLabel type={summary?.eventType ?? null} className="text-foreground" /></span>
              <span className="text-muted-foreground">Pior evento: <span className="font-mono text-foreground">{formatWithUnit(summary?.maxEventLossDb, 'dB', 3)}</span></span>
              <span className="text-muted-foreground">Última medição: <span className="text-foreground">{formatDate(summary?.lastMeasurement)}</span></span>
            </div>
            <p className="text-xs text-muted-foreground">O detalhe completo da medição não está disponível na API.</p>
          </div>
        )}
      </Panel>

      <div className="grid gap-6 xl:grid-cols-5">
        <Panel className="xl:col-span-3" title="Evolução da perda" description="Perda do pior evento ao longo do histórico de medições">
          {measurements.error && !measurements.data ? (
            <ErrorState error={measurements.error} onRetry={() => measurements.mutate()} title="Histórico indisponível" compact />
          ) : measurements.isLoading && !measurements.data ? (
            <SignalLoader label="A carregar o histórico" hint={FIRST_LOAD_HINT} />
          ) : (
            <LossChart measurements={sorted} failLossDb={risk.data?.failLossDb ?? null} />
          )}
        </Panel>

        <Panel className="xl:col-span-2" title="Avaliação de risco" description={risk.data?.asOf ? `Calculada para ${formatDate(risk.data.asOf)}` : 'Fundamentação devolvida pela API'}>
          {risk.error && !risk.data ? (
            <ErrorState error={risk.error} onRetry={() => risk.mutate()} title="Avaliação indisponível" compact />
          ) : risk.isLoading && !risk.data ? (
            <div className="space-y-3 p-5">{Array.from({ length: 4 }).map((_, i) => <Skeleton key={i} className="h-5 w-full" />)}</div>
          ) : risk.data ? (
            <div className="flex flex-col gap-5 p-5">
              <p className="text-xs leading-relaxed text-muted-foreground">{formattedScore.label}.</p>
              {risk.data.reasons.length > 0 ? (
                <div>
                  <h3 className="font-mono text-[10px] uppercase tracking-wider text-muted-foreground">Fundamentação</h3>
                  <ul className="mt-2 space-y-2">
                    {risk.data.reasons.map((reason) => (
                      <li key={reason} className="flex gap-2 text-sm leading-relaxed">
                        <span className="mt-2 size-1 shrink-0 rounded-full bg-primary" aria-hidden />
                        <span className="text-pretty">{reason}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              ) : (
                <p className="text-sm text-muted-foreground">A API não forneceu fundamentação para esta avaliação.</p>
              )}
              {metrics.length > 0 && (
                <dl className="divide-y divide-border/60 border-t border-border/60">
                  {metrics.map((metric) => (
                    <div key={metric.key} className="flex items-baseline justify-between gap-3 py-2 text-sm">
                      <dt className="min-w-0 text-muted-foreground">{humanizeKey(metric.key)}</dt>
                      <dd className="shrink-0 text-right font-mono tabular">{formatMetric(metric)}</dd>
                    </div>
                  ))}
                </dl>
              )}
            </div>
          ) : null}
        </Panel>
      </div>

      <Panel title="Histórico de eventos" description={measurements.data ? `${sorted.length} medições · mais recentes primeiro` : 'Medições OTDR registadas'}>
        {measurements.error && !measurements.data ? (
          <ErrorState error={measurements.error} onRetry={() => measurements.mutate()} compact />
        ) : measurements.isLoading && !measurements.data ? (
          <div className="space-y-2 p-5">{Array.from({ length: 5 }).map((_, i) => <Skeleton key={i} className="h-9 w-full" />)}</div>
        ) : sorted.length === 0 ? (
          <EmptyState title="Sem medições registadas" />
        ) : (
          <>
            <ul className="divide-y divide-border/60 md:hidden">
              {history.map((m, i) => (
                <li key={`${m.date}-${i}`} className="flex items-center justify-between gap-3 px-4 py-3 text-sm">
                  <div className="min-w-0">
                    <p className="tabular">{formatDate(m.date)}</p>
                    <EventLabel type={m.eventType} className="text-xs text-muted-foreground" />
                  </div>
                  <div className="shrink-0 text-right font-mono text-xs tabular">
                    <p>{formatWithUnit(m.maxEventLossDb, 'dB', 3)}</p>
                    <p className="text-muted-foreground">{formatWithUnit(m.eventPositionM, 'm', 0)}</p>
                  </div>
                </li>
              ))}
            </ul>
            <div className="hidden overflow-x-auto md:block">
              <table className="w-full text-sm">
                <thead>
                  <tr className="border-b border-border/70 text-left font-mono text-[10px] uppercase tracking-wider text-muted-foreground">
                    <th scope="col" className="px-5 py-2.5 font-normal">Data</th>
                    <th scope="col" className="px-3 py-2.5 font-normal">Evento</th>
                    <th scope="col" className="px-3 py-2.5 text-right font-normal">Pior evento</th>
                    <th scope="col" className="px-3 py-2.5 text-right font-normal">Variação</th>
                    <th scope="col" className="px-3 py-2.5 text-right font-normal">Perda total</th>
                    <th scope="col" className="px-5 py-2.5 text-right font-normal">Posição</th>
                  </tr>
                </thead>
                <tbody>
                  {history.map((m, i) => (
                    <tr key={`${m.date}-${i}`} className="border-b border-border/40 last:border-0">
                      <td className="px-5 py-2.5 tabular">{formatDate(m.date)}</td>
                      <td className="px-3 py-2.5 text-muted-foreground"><EventLabel type={m.eventType} /></td>
                      <td className="px-3 py-2.5 text-right font-mono tabular">{formatWithUnit(m.maxEventLossDb, 'dB', 3)}</td>
                      <td className="px-3 py-2.5 text-right font-mono tabular text-muted-foreground">{formatWithUnit(m.deltaLossDb, 'dB', 3)}</td>
                      <td className="px-3 py-2.5 text-right font-mono tabular text-muted-foreground">{formatWithUnit(m.totalLossDb, 'dB', 3)}</td>
                      <td className="px-5 py-2.5 text-right font-mono tabular text-muted-foreground">{formatWithUnit(m.eventPositionM, 'm', 0)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            {sorted.length > HISTORY_PREVIEW && (
              <div className="border-t border-border/70 px-5 py-3 text-center">
                <button type="button" onClick={() => setShowAll((v) => !v)} className="text-xs font-medium text-primary hover:underline">
                  {showAll ? 'Mostrar menos' : `Mostrar todas as ${sorted.length} medições`}
                </button>
              </div>
            )}
          </>
        )}
      </Panel>
    </>
  )
}
