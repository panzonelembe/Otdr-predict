import Link from 'next/link'
import { ArrowRight } from 'lucide-react'

const ANOMALY = { x: 440, y: 130 }
const VIEW = { w: 640, h: 360 }

const STRANDS = [
  { id: 'a', d: 'M-20 70 C 160 20, 320 110, 480 50 S 620 40, 660 30', opacity: 0.16, mobile: false },
  { id: 'b', d: 'M-20 110 C 100 90, 240 40, 380 70 S 560 150, 660 120', opacity: 0.28, mobile: true },
  { id: 'c', d: 'M-20 150 C 120 60, 260 200, 400 110 S 600 60, 660 90', opacity: 0.22, mobile: false },
  { id: 'd', d: `M-20 190 C 140 120, 280 170, ${ANOMALY.x} ${ANOMALY.y} S 600 120, 660 150`, opacity: 0.4, mobile: true },
  { id: 'e', d: 'M-20 230 C 160 180, 300 230, 460 170 S 600 180, 660 200', opacity: 0.2, mobile: true },
]

const PULSES = [
  { strand: 'b', duration: '9s', delay: '-2s' },
  { strand: 'd', duration: '7s', delay: '0s' },
  { strand: 'e', duration: '11s', delay: '-6s' },
  { strand: 'a', duration: '13s', delay: '-4s' },
]

const NODES = [
  { x: 120, y: 122 },
  { x: 236, y: 152 },
  { x: 300, y: 61 },
  { x: 380, y: 70 },
  { x: 548, y: 171 },
  { x: 560, y: 118 },
  { x: 214, y: 107 },
]

const WAVEFORM =
  'M300 262 L304 238 L309 268 L360 276 L400 281 L436 285 L438 276 L441 300 L480 305 L520 310 L556 314 L560 304 L564 330 L572 327 L580 332 L588 328 L596 333 L604 329 L612 334 L620 331'

export function OpticalIntelligenceHero() {
  return (
    <section aria-labelledby="hero-title" className="relative isolate -mx-1 overflow-hidden rounded-2xl px-1">
      <div aria-hidden className="pointer-events-none absolute inset-0 -z-10 bg-[radial-gradient(60%_80%_at_85%_30%,rgb(72_217_245/0.10),transparent_70%),radial-gradient(40%_60%_at_10%_90%,rgb(79_124_255/0.08),transparent_70%)]" />

      <div className="grid items-center gap-6 px-5 py-2 md:gap-8 md:px-8 lg:grid-cols-[minmax(0,1fr)_minmax(0,1.15fr)] lg:py-4">
        <div className="flex min-w-0 flex-col gap-4 lg:gap-5">
          <p className="font-mono text-[10px] uppercase tracking-[0.2em] text-primary sm:text-[11px]">
            Inteligência para redes de fibra óptica
          </p>
          <h2 id="hero-title" className="text-balance text-3xl font-semibold leading-[1.08] tracking-tight sm:text-4xl xl:text-5xl">
            Antecipe falhas.{' '}
            <span className="bg-gradient-to-r from-primary via-[hsl(188,80%,55%)] to-[hsl(224,70%,55%)] bg-clip-text text-transparent dark:via-[#8fe9fb] dark:to-[#7b9cff]">
              Proteja a conectividade.
            </span>
          </h2>
          <p className="max-w-lg text-pretty text-sm leading-relaxed text-muted-foreground sm:text-base">
            Transforme medições OTDR em diagnósticos, análise de risco e informação para a manutenção preventiva da rede.
          </p>
          <div className="mt-1 flex flex-wrap items-center gap-x-5 gap-y-3">
            <Link
              href="/fibers"
              className="group inline-flex h-10 items-center gap-2 rounded-lg bg-primary px-4 text-sm font-medium text-primary-foreground shadow-[0_0_0_1px_rgb(72_217_245/0.3),0_8px_28px_-8px_rgb(72_217_245/0.35)] transition-colors hover:bg-primary/90"
            >
              Explorar fibras
              <ArrowRight className="size-4 transition-transform group-hover:translate-x-0.5" aria-hidden />
            </Link>
            <Link href="/alerts" className="text-sm font-medium text-muted-foreground underline-offset-4 transition-colors hover:text-foreground hover:underline">
              Ver alertas
            </Link>
          </div>
        </div>

        <figure className="min-w-0">
          <FiberIllustration />
          <figcaption className="mt-2 text-right font-mono text-[10px] text-muted-foreground/70">
            Ilustração conceptual do diagnóstico de fibra óptica.
          </figcaption>
        </figure>
      </div>
    </section>
  )
}

function FiberIllustration() {
  return (
    <div className="relative mx-auto w-full max-w-[680px]">
      <svg viewBox={`0 0 ${VIEW.w} ${VIEW.h}`} className="block h-auto w-full" role="img" aria-label="Ilustração conceptual de fibras ópticas com impulsos de luz e um traço OTDR com um evento anómalo assinalado.">
        <defs>
          <filter id="hero-glow" x="-20%" y="-50%" width="140%" height="200%">
            <feGaussianBlur stdDeviation="3" />
          </filter>
          <filter id="hero-glow-strong" x="-50%" y="-50%" width="200%" height="200%">
            <feGaussianBlur stdDeviation="6" />
          </filter>
          <linearGradient id="hero-fade" x1="0" x2="1" y1="0" y2="0">
            <stop offset="0" stopColor="white" stopOpacity="0" />
            <stop offset="0.12" stopColor="white" stopOpacity="1" />
            <stop offset="0.9" stopColor="white" stopOpacity="1" />
            <stop offset="1" stopColor="white" stopOpacity="0" />
          </linearGradient>
          <mask id="hero-edge-mask">
            <rect width={VIEW.w} height={VIEW.h} fill="url(#hero-fade)" />
          </mask>
          <linearGradient id="hero-trace" x1="0" x2="1" y1="0" y2="0">
            <stop offset="0" stopColor="#48d9f5" />
            <stop offset="1" stopColor="#7b9cff" />
          </linearGradient>
          <linearGradient id="hero-trace-fill" x1="0" x2="0" y1="0" y2="1">
            <stop offset="0" stopColor="#48d9f5" stopOpacity="0.14" />
            <stop offset="1" stopColor="#48d9f5" stopOpacity="0" />
          </linearGradient>
          {STRANDS.map((s) => (
            <path key={s.id} id={`hero-strand-${s.id}`} d={s.d} />
          ))}
        </defs>

        <g mask="url(#hero-edge-mask)">
          <g className="stroke-border" strokeWidth="0.5" opacity="0.5">
            {[80, 160, 240, 320, 400, 480, 560].map((x) => (
              <line key={x} x1={x} x2={x} y1="0" y2={VIEW.h} strokeDasharray="1 6" />
            ))}
          </g>

          {STRANDS.map((s) => (
            <g key={s.id} className={s.mobile ? undefined : 'max-sm:hidden'}>
              <use href={`#hero-strand-${s.id}`} fill="none" stroke="#48d9f5" strokeWidth="5" opacity={s.opacity * 0.35} filter="url(#hero-glow)" />
              <use href={`#hero-strand-${s.id}`} fill="none" stroke="#48d9f5" strokeWidth="1" opacity={s.opacity * 1.6} />
              <use href={`#hero-strand-${s.id}`} fill="none" stroke="#7b9cff" strokeWidth="0.5" opacity={s.opacity} transform="translate(0 3)" />
            </g>
          ))}

          {PULSES.map((p) => (
            <g key={p.strand} className={STRANDS.find((s) => s.id === p.strand)?.mobile ? undefined : 'max-sm:hidden'}>
              <path
                d={STRANDS.find((s) => s.id === p.strand)!.d}
                pathLength={1}
                fill="none"
                stroke="#a6f0ff"
                strokeWidth="6"
                strokeLinecap="round"
                filter="url(#hero-glow-strong)"
                className="hero-pulse"
                style={{ animationDuration: p.duration, animationDelay: p.delay }}
              />
              <path
                d={STRANDS.find((s) => s.id === p.strand)!.d}
                pathLength={1}
                fill="none"
                stroke="#e6fbff"
                strokeWidth="1.6"
                strokeLinecap="round"
                className="hero-pulse"
                style={{ animationDuration: p.duration, animationDelay: p.delay }}
              />
            </g>
          ))}

          {NODES.map((n, i) => (
            <g key={i} className={i > 3 ? 'max-sm:hidden' : undefined}>
              <circle cx={n.x} cy={n.y} r="5" fill="#48d9f5" opacity="0.12" />
              <circle cx={n.x} cy={n.y} r="2" className="fill-background" stroke="#48d9f5" strokeWidth="1" />
            </g>
          ))}
        </g>

        <g>
          <line x1="300" x2="624" y1="340" y2="340" className="stroke-border" strokeWidth="1" />
          {[300, 381, 462, 543, 624].map((x) => (
            <line key={x} x1={x} x2={x} y1="340" y2="344" className="stroke-border" strokeWidth="1" />
          ))}
          <text x="300" y="232" className="fill-muted-foreground font-mono max-sm:hidden" fontSize="9" letterSpacing="1.2">
            TRAÇO OTDR · dB / km
          </text>
          <path d={`${WAVEFORM} L620 340 L300 340 Z`} fill="url(#hero-trace-fill)" />
          <path d={WAVEFORM} fill="none" stroke="url(#hero-trace)" strokeWidth="1.4" strokeLinejoin="round" />
          <path d={WAVEFORM} pathLength={1} fill="none" stroke="#e6fbff" strokeWidth="2" strokeLinecap="round" filter="url(#hero-glow)" className="hero-scan" />
        </g>

        <g>
          <line x1={ANOMALY.x} x2={ANOMALY.x} y1={ANOMALY.y + 8} y2="340" className="stroke-risk-medium" strokeWidth="1" strokeDasharray="3 4" opacity="0.7" />
          <path d={`M${ANOMALY.x - 28} ${ANOMALY.y + 3} Q ${ANOMALY.x} ${ANOMALY.y - 6}, ${ANOMALY.x + 28} ${ANOMALY.y - 3}`} fill="none" className="stroke-risk-medium" strokeWidth="2" strokeLinecap="round" opacity="0.85" />
          <circle cx={ANOMALY.x + 1} cy="288" r="3" className="fill-risk-failed" />
          <circle cx={ANOMALY.x + 1} cy="288" r="8" className="fill-risk-failed" opacity="0.18" />
          <circle cx={ANOMALY.x} cy={ANOMALY.y} r="16" className="fill-risk-medium hero-anomaly-ring" opacity="0.25" />
          <circle cx={ANOMALY.x} cy={ANOMALY.y} r="9" className="fill-risk-medium" opacity="0.2" filter="url(#hero-glow)" />
          <circle cx={ANOMALY.x} cy={ANOMALY.y} r="3.5" className="fill-risk-medium" />
        </g>
      </svg>

      <div
        className="pointer-events-none absolute flex items-center gap-1.5 rounded-full border border-risk-medium/40 bg-background/80 px-2 py-0.5 font-mono text-[10px] text-risk-medium backdrop-blur-sm sm:px-2.5 sm:py-1 sm:text-[11px]"
        style={{ left: `${(ANOMALY.x / VIEW.w) * 100}%`, top: `${(ANOMALY.y / VIEW.h) * 100}%`, transform: 'translate(14px, calc(-100% - 12px))' }}
      >
        <span className="size-1.5 rounded-full bg-risk-medium" aria-hidden />
        Evento anómalo
      </div>
    </div>
  )
}
