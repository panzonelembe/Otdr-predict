'use client'

import { CartesianGrid, Line, LineChart, ReferenceLine, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { eventLabel } from '@/lib/labels'
import { formatDate, formatNumber, formatShortDate, parseDate } from '@/lib/formatters'
import type { Measurement } from '@/types/api'

interface Point {
  t: number
  loss: number
  delta: number | null
  event: string | null
  date: string | null
}

function ChartTooltip({ active, payload }: { active?: boolean; payload?: Array<{ payload: Point }> }) {
  if (!active || !payload?.length) return null
  const point = payload[0].payload
  return (
    <div className="rounded-md border border-border bg-popover px-3 py-2 text-xs shadow-lg">
      <p className="font-medium tabular">{formatDate(point.date)}</p>
      <p className="mt-1 text-muted-foreground">
        Pior evento: <span className="font-mono text-foreground tabular">{formatNumber(point.loss, 3)} dB</span>
      </p>
      {point.delta !== null && (
        <p className="text-muted-foreground">
          Variação: <span className="font-mono text-foreground tabular">{formatNumber(point.delta, 3)} dB</span>
        </p>
      )}
      {point.event && <p className="mt-1 text-muted-foreground">{eventLabel(point.event)}</p>}
    </div>
  )
}

export function LossChart({ measurements, failLossDb }: { measurements: Measurement[]; failLossDb: number | null }) {
  const points: Point[] = measurements
    .map((m) => ({ t: parseDate(m.date)?.getTime() ?? NaN, loss: m.maxEventLossDb ?? NaN, delta: m.deltaLossDb, event: m.eventType, date: m.date }))
    .filter((p) => Number.isFinite(p.t) && Number.isFinite(p.loss))
    .sort((a, b) => a.t - b.t)

  if (points.length < 2) {
    return <p className="px-5 py-10 text-center text-sm text-muted-foreground">Medições insuficientes para traçar a evolução da perda.</p>
  }

  const maxLoss = Math.max(...points.map((p) => p.loss), failLossDb ?? 0)
  const first = points[0].date
  const last = points[points.length - 1].date

  return (
    <figure className="px-2 pb-4 pt-5 sm:px-4">
      <div className="h-56 w-full sm:h-72" role="img" aria-label={`Evolução da perda do pior evento entre ${formatDate(first)} e ${formatDate(last)}, ${points.length} medições.`}>
        <ResponsiveContainer width="100%" height="100%">
          <LineChart data={points} margin={{ top: 8, right: 12, bottom: 0, left: -8 }}>
            <CartesianGrid stroke="var(--border)" strokeDasharray="3 3" vertical={false} />
            <XAxis
              dataKey="t"
              type="number"
              scale="time"
              domain={['dataMin', 'dataMax']}
              tickFormatter={formatShortDate}
              tick={{ fill: 'var(--muted-foreground)', fontSize: 10 }}
              axisLine={{ stroke: 'var(--border)' }}
              tickLine={false}
              minTickGap={28}
            />
            <YAxis
              domain={[0, Math.ceil(maxLoss * 1.15 * 10) / 10]}
              tickFormatter={(v: number) => formatNumber(v, 1)}
              tick={{ fill: 'var(--muted-foreground)', fontSize: 10 }}
              axisLine={false}
              tickLine={false}
              width={40}
            />
            <Tooltip content={<ChartTooltip />} cursor={{ stroke: 'var(--primary)', strokeOpacity: 0.3 }} />
            {failLossDb !== null && (
              <ReferenceLine
                y={failLossDb}
                stroke="var(--risk-failed)"
                strokeDasharray="5 4"
                label={{ value: `Limiar ${formatNumber(failLossDb, 2)} dB`, position: 'insideTopRight', fill: 'var(--risk-failed)', fontSize: 10 }}
              />
            )}
            <Line type="monotone" dataKey="loss" stroke="var(--primary)" strokeWidth={2} dot={false} activeDot={{ r: 4, fill: 'var(--primary)' }} isAnimationActive={false} />
          </LineChart>
        </ResponsiveContainer>
      </div>
      <figcaption className="mt-3 flex flex-wrap items-center gap-x-4 gap-y-1 px-3 text-[11px] text-muted-foreground">
        <span className="flex items-center gap-1.5"><span className="h-0.5 w-4 rounded bg-primary" aria-hidden />Perda do pior evento (dB)</span>
        {failLossDb !== null ? (
          <span className="flex items-center gap-1.5"><span className="h-0 w-4 border-t border-dashed border-risk-failed" aria-hidden />Limiar de falha</span>
        ) : (
          <span>Limiar de falha não fornecido pela API</span>
        )}
      </figcaption>
    </figure>
  )
}
