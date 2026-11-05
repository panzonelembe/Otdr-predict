# Contrato da API — OTDR Predict (para o front)

Fonte de verdade técnica: `GET /openapi.json` (e `/docs`). Este documento explica o que o OpenAPI não diz.
Todos os exemplos abaixo são respostas reais da API com o dataset simulado, excepto onde indicado.

- **Base:** `http://127.0.0.1:8000` (dev). Só métodos `GET`. Sem autenticação (ainda).
- **CORS:** aceita `http://localhost:3000` e `http://127.0.0.1:3000`. Outra origem (ex.: URL da Vercel) → `CORS_ORIGINS`
  ou `CORS_ORIGIN_REGEX` no `backend/.env`. A pré-visualização do v0 na nuvem NÃO alcança o `localhost`: usar mock.
- **Erros:** `404 {"detail":"Fibra 'X' não encontrada."}`; `422` para parâmetros inválidos.
- **Datas:** ISO 8601 **sem fuso** (`2026-06-29T03:00:00`). Tratar como hora local do laboratório.
- **Nulos:** valores em falta vêm como `null`, nunca `NaN`.

## REGRA OBRIGATÓRIA: banner de dados simulados
`GET /meta` devolve `is_simulated` e `warning`. Se `is_simulated === true`, mostrar o banner **em todas as páginas**,
com o texto de `warning`. Nunca esconder.

## Endpoints

| Rota | Para quê | Parâmetros |
|---|---|---|
| `GET /health` | API de pé → `{"status":"ok"}` | — |
| `GET /meta` | banner, resumo do dataset | — |
| `GET /fibers` | lista de fibras com risco + contagens | `q`, `level`, `event_type`, `sort` (`risk`\|`delta_loss`\|`fiber_id`\|`last_seen`, default `risk`), `limit` 1–500 (50), `offset` |
| `GET /fibers/{id}` | resumo de uma fibra | — |
| `GET /fibers/{id}/measurements` | histórico (ordem cronológica) | `start`, `end` (AAAA-MM-DD, inclusivos), `limit` 1–5000 (1000; com `limit` vêm as **mais recentes**) |
| `GET /fibers/{id}/risk` | risco detalhado, motivos, métricas | — |
| `GET /alerts` | alertas activos | `days` 1–365, `severity` (`critical`\|`high`\|`medium`), `limit` 1–500 |

## Tipos (TypeScript)

```ts
type EventType = "normal"|"fiber_tapping"|"bad_splice"|"bending_event"|"dirty_connector"|"fiber_cut";
type RiskLevel = "low"|"medium"|"high"|"failed";
type RiskMethod = "rules"|"ml_model";
type Severity = "critical"|"high"|"medium";
type AlertKind = "failure"|"high_risk"|"medium_risk"|"tapping";

interface DatasetInfo { n_fibers:number; n_rows:number; start_date:string; end_date:string;
  n_fibers_with_failure:number|null; n_fibers_failed_in_window:number|null; positive_rate:number|null; horizon_days:number|null; }
interface MetaResponse { app:string; version:string; data_source:"synthetic"|"real"; is_simulated:boolean;
  warning:string|null; data_available:boolean; dataset:DatasetInfo|null; hint:string|null; }

interface Measurement { timestamp:string; wavelength_nm:number; pulse_ns:number; snr_db:number;
  total_loss_db:number; delta_loss_db:number; n_events:number; max_event_loss_db:number;
  max_reflectance_db:number|null; event_position_m:number; event_type:EventType; }

interface RiskInfo { score:number /*0-1*/; level:RiskLevel; method:RiskMethod; horizon_days:number; reasons:string[]; }
interface RiskMetrics { current_event_loss_db:number; slope_db_per_day:number|null; days_to_threshold:number|null; }
interface RiskDetail extends RiskInfo { fiber_id:string; as_of:string; fail_loss_db:number; metrics:RiskMetrics; }

interface FiberSummary { fiber_id:string; fiber_length_km:number; n_measurements:number; first_timestamp:string;
  last_timestamp:string; baseline_loss_db:number; last:Measurement; risk:RiskInfo|null; }
interface FiberList { total:number; counts:Record<RiskLevel,number>; items:FiberSummary[]; }
interface MeasurementsResponse { fiber_id:string; baseline_loss_db:number; total:number; items:Measurement[]; }

interface Alert { id:string; fiber_id:string; kind:AlertKind; severity:Severity; message:string;
  timestamp:string; risk_score:number; event_type:EventType; }
interface AlertList { as_of:string; window_days:number; total:number; items:Alert[]; }
```

## Exemplos reais

`GET /meta`
```json
{"app":"OTDR Predict API","version":"0.1.0","data_source":"synthetic","is_simulated":true,
 "warning":"Dados simulados – demonstração. Os resultados mostram que o método funciona, não o desempenho em redes reais.",
 "data_available":true,
 "dataset":{"n_fibers":200,"n_rows":31012,"start_date":"2026-01-01","end_date":"2026-06-29",
            "n_fibers_with_failure":70,"positive_rate":0.0144,"horizon_days":7},"hint":null}
```
`GET /fibers?limit=1` (cortado)
```json
{"total":200,"counts":{"low":135,"medium":7,"high":1,"failed":57},
 "items":[{"fiber_id":"F172","fiber_length_km":21.87,"n_measurements":17,
  "first_timestamp":"2026-01-01T03:00:00","last_timestamp":"2026-01-17T03:00:00","baseline_loss_db":6.1105,
  "last":{"timestamp":"2026-01-17T03:00:00","wavelength_nm":1650,"pulse_ns":100,"snr_db":18.1,
          "total_loss_db":46.169,"delta_loss_db":40.058499999999995,"n_events":2,"max_event_loss_db":40.0,
          "max_reflectance_db":-14.2,"event_position_m":11605.1,"event_type":"fiber_cut"},
  "risk":{"score":1.0,"level":"failed","method":"rules","horizon_days":7,
          "reasons":["A última medição indica corte da fibra."]}}]}
```
`GET /fibers/F120/risk` (risco alto, método regras)
```json
{"score":0.808,"level":"high","method":"rules","horizon_days":7,
 "reasons":["A perda sobe 0,097 dB/dia e deve atingir o limite de falha (3,0 dB) em cerca de 6 dias.",
            "Perda do evento em 2,42 dB, perto do limite de falha (3,0 dB)."],
 "fiber_id":"F120","as_of":"2026-06-29T03:00:00","fail_loss_db":3.0,
 "metrics":{"current_event_loss_db":2.423,"slope_db_per_day":0.0969,"days_to_threshold":6.0}}
```
Com o modelo activo, a mesma resposta tem `"method":"ml_model"`, `score` = probabilidade calibrada e o 1.º motivo é
*"O modelo de IA estima 87% de probabilidade de falha nos próximos 7 dias."* (formato idêntico; exemplo ilustrativo).

`GET /alerts` (um item)
```json
{"id":"F120:high_risk:2026-06-29","fiber_id":"F120","kind":"high_risk","severity":"high",
 "message":"F120: risco alto de falha nos próximos 7 dias (índice 0.81).",
 "timestamp":"2026-06-29T03:00:00","risk_score":0.808,"event_type":"dirty_connector"}
```

## Como interpretar (armadilhas conhecidas)

1. **`score` só é probabilidade quando `method === "ml_model"`.** Com `rules` é um índice 0–1 para ordenar. No ecrã:
   `ml_model` → "Probabilidade 87%"; `rules` → "Índice de risco 0,81" (não escrever "%").
   Mostrar sempre o `method` (etiqueta "IA" / "Regras").
2. **`level === "failed"` quer dizer "a fibra já falhou"** (corte, ou perda do evento ≥ limite menos 0,10 dB de tolerância).
   Inclui falhas antigas: F172 falhou em janeiro. Para o painel principal, o número que importa são os **alertas activos**
   (`/alerts`), não `counts.failed`. Mostrar `counts.failed` como "fibras já falhadas (histórico)".
3. **Em fibras `failed` esconder `metrics`**: `days_to_threshold`/`slope` não fazem sentido (ex.: F172 por corte).
4. **O limite de falha compara-se com `max_event_loss_db`, não com `delta_loss_db`.** No gráfico de detalhe: série
   `max_event_loss_db` ao longo do tempo + linha horizontal em `fail_loss_db` (vem de `/risk`).
   `delta_loss_db` (perda total − referência) serve para um segundo gráfico, opcional.
5. **Arredondar no front:** `delta_loss_db` vem com ruído de vírgula flutuante (`40.058499999999995`). Mostrar 2 casas.
6. **`n_fibers_with_failure` (70) são falhas PLANEADAS** (inclui 14 que ocorrem depois da janela observada).
   O número de falhas observadas no período vem em `n_fibers_failed_in_window` (56): usar esse campo no painel.
7. **`max_reflectance_db` pode ser `null`.** `event_position_m` está em metros.
8. **`/alerts`**: um alerta por fibra, do mais grave ao menos grave, só fibras medidas nos últimos `window_days` (14).
   `as_of` é o "agora" do painel (última medição do dataset, **não** a data de hoje). Usar `as_of` nas legendas
   ("há 3 dias" relativo a `as_of`).
9. **Paginação de `/fibers`:** `total` é antes de paginar; `counts` ignora filtros (sempre o dataset todo).
10. **Estados vazios:** com `data_available: false` a lista vem vazia e `hint` explica porquê. Mostrar `hint`.

## Mapa ecrã → pedidos (sugestão)

| Ecrã | Pedidos |
|---|---|
| Visão geral | `/meta` + `/fibers?limit=5` (counts e top risco) + `/alerts` |
| Lista de fibras | `/fibers` com `q`, `level`, `event_type`, `sort`, `limit`, `offset` |
| Detalhe da fibra | `/fibers/{id}` + `/fibers/{id}/measurements` + `/fibers/{id}/risk` |
| Alertas | `/alerts?severity=...&days=...` |

## Mock

Variável `NEXT_PUBLIC_USE_MOCK=true` → ler de ficheiros JSON copiados dos exemplos acima (cada rota → um ficheiro).
Com `false`, `fetch` à API. Gerar os tipos a partir de `/openapi.json` (ex.: `openapi-typescript`).
