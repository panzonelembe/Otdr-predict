import { Activity, Brain, Cpu, Database, Gauge, ShieldAlert, TriangleAlert, Waypoints } from 'lucide-react'
import { PageHeader, Panel } from '@/components/shared/panel'
import { StatusBadge } from '@/components/shared/badges'
import { EVENT_LABEL } from '@/lib/labels'
import { RISK_LEVELS } from '@/types/api'

const PIPELINE = [
  { icon: Activity, title: 'Medição OTDR', body: 'Cada traço regista a perda total, os eventos ao longo da fibra, a reflectância e a relação sinal-ruído.' },
  { icon: Database, title: 'Histórico', body: 'As medições são guardadas por fibra e comparadas com uma referência para obter a variação da perda.' },
  { icon: Waypoints, title: 'Diagnóstico', body: 'O evento dominante é identificado: emenda, curvatura, conector, corte ou possível escuta.' },
  { icon: Gauge, title: 'Avaliação de risco', body: 'O modelo de IA ou as regras classificam a fibra e justificam o resultado.' },
]

const LEVEL_TEXT: Record<(typeof RISK_LEVELS)[number], string> = {
  low: 'Comportamento estável, dentro dos limites esperados.',
  medium: 'Sinais de degradação que justificam acompanhamento.',
  high: 'Degradação significativa; recomenda-se investigação em breve.',
  failed: 'Os dados mostram que a perda já ultrapassou o limiar de falha. É um estado observado, não uma previsão.',
}

const EVENT_TEXT: Record<string, string> = {
  fiber_tapping: 'Assinatura compatível com extracção de sinal. Tratada como questão de segurança.',
  bad_splice: 'Perda localizada numa emenda, geralmente estável mas acima do esperado.',
  bending_event: 'Perda dependente de curvatura excessiva, que tende a agravar-se.',
  dirty_connector: 'Reflectância e perda elevadas num conector, normalmente corrigíveis por limpeza.',
  fiber_cut: 'Interrupção física da fibra, com perda abrupta.',
}

export function Methodology() {
  return (
    <>
      <PageHeader
        eyebrow="Metodologia"
        title="Como a avaliação é feita"
        description="O OTDR Predict transforma medições de reflectometria óptica no domínio do tempo (OTDR) em diagnóstico de falhas e avaliação preditiva de risco."
      />

      <Panel title="Fluxo de análise" bodyClassName="p-4 sm:p-5">
        <ol className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
          {PIPELINE.map((step, i) => (
            <li key={step.title} className="flex gap-3 rounded-lg border border-border/70 bg-surface/60 p-4">
              <span className="flex size-8 shrink-0 items-center justify-center rounded-md border border-primary/30 bg-primary/10 text-primary">
                <step.icon className="size-4" aria-hidden />
              </span>
              <div className="min-w-0">
                <p className="text-sm font-medium"><span className="mr-1.5 font-mono text-xs text-muted-foreground">{i + 1}.</span>{step.title}</p>
                <p className="mt-1 text-pretty text-xs leading-relaxed text-muted-foreground">{step.body}</p>
              </div>
            </li>
          ))}
        </ol>
      </Panel>

      <div className="grid gap-6 lg:grid-cols-2">
        <Panel title="Métodos de avaliação" description="As duas pontuações têm significados diferentes e não são directamente comparáveis." bodyClassName="flex flex-col gap-4 p-5">
          <div className="flex gap-3">
            <Brain className="mt-0.5 size-4 shrink-0 text-violet" aria-hidden />
            <div>
              <p className="text-sm font-medium">Modelo de IA</p>
              <p className="mt-1 text-pretty text-xs leading-relaxed text-muted-foreground">
                Estima a probabilidade de falha nos próximos 7 dias, entre 0 e 1. É apresentada em percentagem.
              </p>
            </div>
          </div>
          <div className="flex gap-3">
            <Cpu className="mt-0.5 size-4 shrink-0 text-signal" aria-hidden />
            <div>
              <p className="text-sm font-medium">Regras</p>
              <p className="mt-1 text-pretty text-xs leading-relaxed text-muted-foreground">
                Produz um índice de risco a partir de limiares e tendências. Não é uma probabilidade, pelo que nunca leva o símbolo de percentagem.
              </p>
            </div>
          </div>
        </Panel>

        <Panel title="Níveis de risco" bodyClassName="p-5">
          <dl className="flex flex-col gap-3.5">
            {RISK_LEVELS.map((level) => (
              <div key={level} className="flex flex-col gap-1.5 sm:flex-row sm:items-start sm:gap-4">
                <dt className="shrink-0 sm:w-36"><StatusBadge level={level} /></dt>
                <dd className="text-pretty text-xs leading-relaxed text-muted-foreground">{LEVEL_TEXT[level]}</dd>
              </div>
            ))}
          </dl>
        </Panel>
      </div>

      <Panel title="Tipos de evento" bodyClassName="p-5">
        <dl className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
          {Object.entries(EVENT_TEXT).map(([key, text]) => (
            <div key={key}>
              <dt className="flex items-center gap-1.5 text-sm font-medium">
                {key === 'fiber_tapping' && <ShieldAlert className="size-3.5 text-violet" aria-hidden />}
                {EVENT_LABEL[key]}
              </dt>
              <dd className="mt-1 text-pretty text-xs leading-relaxed text-muted-foreground">{text}</dd>
            </div>
          ))}
        </dl>
      </Panel>

      <div role="note" className="flex items-start gap-3 rounded-lg border border-risk-medium/25 bg-risk-medium/[0.05] px-4 py-3 text-xs leading-relaxed">
        <TriangleAlert className="mt-0.5 size-4 shrink-0 text-risk-medium" aria-hidden />
        <p className="text-pretty text-muted-foreground">
          <span className="font-semibold text-foreground">Limitações.</span> As avaliações dependem da qualidade e frequência das medições. Quando a API indica um ambiente simulado, os resultados são gerados a partir de dados sintéticos e não representam o estado real de uma rede de fibra óptica.
        </p>
      </div>
    </>
  )
}
