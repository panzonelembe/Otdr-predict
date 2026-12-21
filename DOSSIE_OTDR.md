# Dossiê Técnico — OTDR Predict

Data da auditoria: 2026-10-26. Escopo: leitura do projeto existente, análise dos dados, testes e chamadas HTTP. Não foram instalados pacotes, alterados arquivos preexistentes ou regenerados os dados durante esta auditoria. O único arquivo criado é este dossiê.

## Passo 1 — Inventário

### Ambiente e método

- Sistema: Linux Mint 21.3 (Virginia), base Ubuntu Jammy, Linux x86_64.
- Python selecionado: `/home/noelmy/Documentos/otdr-predict/.venv/bin/python`, Python 3.10.12; pip 26.2.2. Ambiente já existente na raiz.
- `find`, `python3`, o interpretador do venv e os comandos `ss`, `grep` e `pytest` foram usados. A árvore exclui `.venv`, `__pycache__` e `.pytest_cache` conforme solicitado.
- A pasta não contém `.git`; logo não foi possível verificar status, tracked/untracked nem o conteúdo histórico.
- A base `data/synthetic/otdr.sqlite` já existia no início da auditoria. Seu mtime (1793025462373687624 ns) era posterior ao CSV (1792910608000000000 ns). O código só reconstrói SQLite sintética quando o CSV é mais novo ou a base não existe; por isso a API não precisou gravar/reconstruir durante as consultas. `PRAGMA integrity_check` foi `ok` em uma validação anterior; a auditoria também consultou a API sem alterar o CSV.

### Árvore, tamanho e linhas

Tamanhos e linhas obtidos por leitura de cada arquivo em UTF-8. A SQLite é binária; linhas não se aplicam. DOSSIE_OTDR.md ainda não existia no momento do inventário e, por isso, não aparece nesta tabela.

| Arquivo | Bytes | Linhas |
|---|---:|---:|
| `.gitignore` | 494 | 33 |
| `README.md` | 4329 | 102 |
| `backend/.env.example` | 1012 | 25 |
| `backend/app/__init__.py` | 0 | 0 |
| `backend/app/config.py` | 3481 | 96 |
| `backend/app/db.py` | 5568 | 149 |
| `backend/app/deps.py` | 2137 | 63 |
| `backend/app/main.py` | 1225 | 44 |
| `backend/app/routes/__init__.py` | 0 | 0 |
| `backend/app/routes/alerts.py` | 3087 | 69 |
| `backend/app/routes/fibers.py` | 4630 | 109 |
| `backend/app/routes/meta.py` | 2106 | 56 |
| `backend/app/routes/risk.py` | 1102 | 27 |
| `backend/app/schemas.py` | 5555 | 124 |
| `backend/ml/__init__.py` | 0 | 0 |
| `backend/ml/models/__init__.py` | 0 | 0 |
| `backend/ml/models/baseline.py` | 6001 | 129 |
| `backend/ml/simulator/__init__.py` | 0 | 0 |
| `backend/ml/simulator/degradation.py` | 2049 | 58 |
| `backend/ml/simulator/generate.py` | 8189 | 192 |
| `backend/ml/simulator/params.py` | 3406 | 72 |
| `backend/ml/simulator/plot_examples.py` | 1729 | 37 |
| `backend/ml/simulator/scenarios.py` | 5601 | 145 |
| `backend/ml/simulator/windows.py` | 1381 | 37 |
| `backend/requirements.txt` | 405 | 21 |
| `backend/tests/__init__.py` | 0 | 0 |
| `backend/tests/test_api.py` | 1551 | 48 |
| `backend/tests/test_fibers.py` | 5142 | 127 |
| `backend/tests/test_risk.py` | 7381 | 180 |
| `backend/tests/test_simulator.py` | 1702 | 54 |
| `data/synthetic/otdr.sqlite` | 4317184 | N/A (binário) |
| `data/synthetic/synthetic_measurements.csv` | 3062925 | 31013 (cabeçalho + 31012 linhas) |
| `data/synthetic/synthetic_meta.json` | 1864 | 96 |
| `docs/contrato-de-dados.md` | 2800 | 43 |
| `docs/limitacoes.md` | 1442 | 17 |

### Presença de artefatos solicitados

| Item | Resultado observado |
|---|---|
| `data/raw/OTDR_data.csv` | NÃO existe. Classes/distribuição do dataset público: **NÃO VERIFICADO**, pois o ficheiro não está presente. |
| `.git` | Não existe na raiz. |
| `.env` na raiz | Não existe. |
| `backend/.env` | Não existe; só existe `backend/.env.example`. |
| Ficheiros `.sor` | Nenhum encontrado. |
| Modelos `.joblib`, `.pkl`, `.pt`, `.h5`, JSON específico de XGBoost | Nenhum encontrado. O único JSON de dados encontrado é `data/synthetic/synthetic_meta.json`. |
| `test_routes.py` | Não existe. |
| `deps.py` | Existe apenas em `backend/app/deps.py`, local esperado. |
| `risk.py` | Existe apenas em `backend/app/routes/risk.py`, local esperado. |
| `alerts.py` | Existe apenas em `backend/app/routes/alerts.py`, local esperado. |
| `baseline.py` | Existe apenas em `backend/ml/models/baseline.py`, local esperado. |

O filtro de busca encontrou exatamente os quatro arquivos Python acima nos respectivos locais; não encontrou cópias em locais estranhos. A análise estática não encontrou `TODO` ou `FIXME`. Há um `pass` em `backend/app/config.py` no fallback para metadata inválido, não é um bloco vazio de funcionalidade pendente.

## Passo 2 — Código, ficheiro a ficheiro

### Resumo e dependências internas

| Ficheiro | Finalidade | Dependências internas / constantes e notas |
|---|---|---|
| `backend/app/__init__.py` | Pacote Python vazio. | Sem dependências, símbolos ou código morto. |
| `backend/app/config.py` | Configuração Pydantic, caminhos e defaults. | Usa `BACKEND_DIR`, `PROJECT_ROOT`, `Settings`, `get_settings`; lê `backend/.env`; default `data_source=synthetic`, `baseline_window=10`, `fail_loss_db=3.0`, `default_horizon_days=7`, `alert_window_days=14`. Comentário inicial afirma que basta trocar fonte para real, mas importação real não existe. Transcrição integral abaixo. |
| `backend/app/db.py` | Constrói e lê SQLite; baseline/delta; resumos e serialização. | Usa `Settings`, pandas, SQLite. `MEASUREMENT_COLUMNS` contém 13 campos do contrato. PK `(fiber_id,timestamp)`. SQLite é construída quando ausente/desatualizada; troca via `os.replace` após `.tmp`. `BASELINE_WINDOW` vem da configuração; baseline é mediana das primeiras N linhas. |
| `backend/app/deps.py` | Dependência FastAPI que calcula/cacheia risco global. | Usa `assess_all`, `RiskInfo`; `LEVELS=(low,medium,high,failed)`, cache global de uma entrada. `_compute` chama o baseline. Comentário prevê substituir por modelo futuro, mas não há esse modelo. |
| `backend/app/main.py` | Cria a aplicação FastAPI, CORS e registra routers. | Registra `meta`, `fibers`, `risk`, `alerts`; endpoint `/health`; objeto ASGI `app`. Descrição do app fala em diagnóstico/previsão, mas hoje risco é apenas por regras. Transcrição integral abaixo. |
| `backend/app/schemas.py` | Contratos de resposta Pydantic/OpenAPI. | Enumera `EventType`, `RiskLevel`, `RiskMethod`, `Severity`, `AlertKind`; modelos `DatasetInfo`, `MetaResponse`, `Measurement`, `RiskInfo`, `RiskMetrics`, `RiskDetail`, `FiberSummary`, `FiberList`, `MeasurementsResponse`, `Alert`, `AlertList`. A nota exclui `failure_within_h` e `gt_*` do payload da API. Transcrição integral abaixo. |
| `backend/app/routes/__init__.py` | Pacote de routers vazio. | Sem símbolos. |
| `backend/app/routes/alerts.py` | Calcula lista de alertas recentes e ordena por gravidade. | Usa `Assessments`, `Settings`; `SEVERITY_ORDER={critical:0,high:1,medium:2}`. Um alerta por fibra. Só declara `days` e `severity`; `limit` passado na query é ignorado. |
| `backend/app/routes/fibers.py` | Lista, filtra, pagina, detalha fibras e medições. | Usa funções de `db`, `Assessments`, schemas; `limit` fibras 1–500; `limit` medições 1–5000; `start/end` inclusivos por data. |
| `backend/app/routes/meta.py` | Expõe fonte, aviso e resumo do dataset. | Usa metadata JSON; mensagem `SIMULATED_WARNING`; reporta `n_fibers_with_failure` diretamente do meta, que significa falha planeada até ao tail, não necessariamente observada. |
| `backend/app/routes/risk.py` | Expõe risco detalhado para uma fibra. | Usa `Assessments`; responde 404 para ID inexistente; sempre `method=rules` na implementação atual. Transcrição integral abaixo. |
| `backend/ml/__init__.py` | Pacote Python vazio. | Sem símbolos. |
| `backend/ml/models/__init__.py` | Pacote Python vazio. | Sem símbolos. |
| `backend/ml/models/baseline.py` | Risco explicável por limiares e regressão linear de tendência. | Usa NumPy/pandas; `METHOD="rules"`; `RuleParams` defaults: suavização 3 medições, janela 14 dias, mínimo 5 pontos, inclinação 0,01 dB/dia, anomalia 0,30 dB, alto a 0,8 do limite, horizonte médio `3.0*H`, tolerância de falha 0,10 dB. Score não calibrado. Transcrição integral abaixo. |
| `backend/ml/simulator/__init__.py` | Pacote Python vazio. | Sem símbolos. |
| `backend/ml/simulator/degradation.py` | Gera arrays de curvas de perda. | Usa NumPy; `gradual` potência aleatória 1.0–2.5 e ruído multiplicativo 4%; `intermittent` potência 1.0–2.0 e ruído 15%; `stepwise` 3–6 degraus, níveis uniformes 0.05–1.0 e ruído 2%; `constant`/`step_once` ruído 2%; rampa limita x a 0–1. |
| `backend/ml/simulator/generate.py` | Gera CSV sintético/meta e rótulo supervisionado. | Usa `Config`, `FiberPlan`, `plan_fiber`; `CONTRACT_COLUMNS` 13, `GT_COLUMNS` 3. `n_days=180` e `tail_days=30` por defaults de Config. `failure_within_h = 1` se `0 <= failure_day - idx <= H`. Meta calcula “com falha” pela presença de `gt_days_to_failure`, incluindo tail. |
| `backend/ml/simulator/params.py` | Defaults e premissas do simulador. | `Config`: seed 42, 200 fibras, 180 dias, H=7, data início 2026-01-01, hora 3, missing 0.03, tail 30; parâmetros físicos e pesos transcritos abaixo. |
| `backend/ml/simulator/plot_examples.py` | Produz gráfico de exemplo por cenário. | Lê CSV, matplotlib; figura 4×2, tamanho 13×11, baseline nas primeiras 10 medições, corta delta em 8 dB, legenda fixa em 7 dias, salva PNG a 110 dpi em `data/synthetic/exemplos_cenarios.png`; este PNG não existia no inventário. |
| `backend/ml/simulator/scenarios.py` | Define eventos, planos e cenários por fibra. | Usa `Config`, funções de degradação. Eventos estáticos ficam entre 0,02–1,0 do comprimento; anomalia estável 0,35–1,0 dB; tapping inicia em índice 5 até `n_days-1` e perde 0,4–1,2 dB; reparo usa 20–60 dias, pico 0,35–0,75×falha, limitado a 0,95×falha; cenários com falha usam `degrade_days` (20–90) e pico 1,05×falha; corte ocorre em índice 10 até T−1 e posição 0,1–1,0×comprimento. |
| `backend/ml/simulator/windows.py` | Anexa P1..P30 amostradas do dataset público. | Usa pandas/NumPy; requer `OTDR_data.csv`, não encontrado. `CLASS_MAP`: normal=0, fiber_tapping=1, bad_splice=2, bending_event=3, dirty_connector=4, fiber_cut=5; sem dataset, execução não verificada. |
| `backend/requirements.txt` | Dependências diretas pinadas. | FastAPI/Uvicorn/Pydantic, NumPy/pandas/sklearn/XGBoost/joblib, matplotlib, pytest/httpx. Títulos `# --- API ---` aparecem duas vezes; pins diretos não congelam transitivas. |
| `backend/tests/__init__.py` | Pacote de testes vazio. | Sem símbolos. |
| `backend/tests/test_api.py` | Testes de health, meta e CORS. | Usa TestClient e dependency override. Não testa execução de servidor Uvicorn externo nem todos os endpoints. |
| `backend/tests/test_fibers.py` | Testes do contrato SQLite e rotas de fibras. | Dataset temporário via simulator; testa filtros, paginação, histórico, reconstrução por CSV. Não testa todos os parâmetros/limites extremos. |
| `backend/tests/test_risk.py` | Testes unitários da regra e integração de risco/alertas. | Séries diárias feitas com `freq="D"`, H=7, falha=3.0; cobertura descrita no Passo 5. |
| `backend/tests/test_simulator.py` | Invariantes de geração e rótulo. | Config de teste 60 fibras, 120 dias, seed 1. |

### Assinaturas dos restantes ficheiros Python

Assinaturas obtidas por AST. Classes sem método escrito estão indicadas como classe; decorators/dataclasses podem gerar construtores em runtime. Os seis ficheiros transcritos integralmente não são repetidos aqui.

```text
app/db.py
_build_from_csv(csv: Path, db: Path) -> None
ensure_database(settings: Settings) -> Optional[Path]
_load(db_path: str, mtime_ns: int, baseline_window: int) -> pd.DataFrame
load_measurements(settings: Settings) -> Optional[pd.DataFrame]
dataset_summary(settings: Settings) -> Optional[dict]
fiber_summaries(settings: Settings) -> Optional[pd.DataFrame]
fiber_measurements(settings: Settings, fiber_id: str, start: Optional[pd.Timestamp]=None, end_exclusive: Optional[pd.Timestamp]=None, limit: Optional[int]=None) -> Optional[Tuple[float, int, pd.DataFrame]]
to_records(df: pd.DataFrame) -> list

app/deps.py
class Assessments (as_of: pd.Timestamp; horizon_days: int; fail_loss_db: float; by_fiber: Dict[str, dict]; counts: Dict[str, int])
_compute(settings: Settings, df: pd.DataFrame) -> Assessments
get_assessments(settings: Settings=Depends(get_settings)) -> Optional[Assessments]
risk_info(a: Assessments, fiber_id: str) -> Optional[RiskInfo]

app/routes/alerts.py
_alert_for(r: dict, horizon: int, cutoff: pd.Timestamp) -> (retorno não anotado)
list_alerts(days: Optional[int], severity: Optional[Severity], settings: Settings, a: Optional[Assessments]) -> (retorno não anotado)

app/routes/fibers.py
_to_summary(rec: dict, a: Optional[Assessments]) -> FiberSummary
list_fibers(q: Optional[str], level: Optional[RiskLevel], event_type: Optional[EventType], sort: Literal['risk','delta_loss','fiber_id','last_seen'], limit: int, offset: int, settings: Settings, a: Optional[Assessments]) -> (retorno não anotado)
get_fiber(fiber_id: str, settings: Settings, a: Optional[Assessments]) -> (retorno não anotado)
get_measurements(fiber_id: str, start: Optional[date], end: Optional[date], limit: int, settings: Settings) -> (retorno não anotado)

app/routes/meta.py
_simulator_extras(settings: Settings) -> dict
meta(settings: Settings) -> (retorno não anotado)

ml/simulator/degradation.py
_ramp(T: int, onset: int, end: int, power: float) -> np.ndarray
gradual(T, onset, end, peak, rng, power=None) -> (retorno não anotado)
intermittent(T, onset, end, peak, rng) -> (retorno não anotado)
stepwise(T, onset, end, peak, rng, n_steps=None) -> (retorno não anotado)
constant(T, level, rng) -> (retorno não anotado)
step_once(T, at, level, rng) -> (retorno não anotado)
repair(curve, day) -> (retorno não anotado)

ml/simulator/generate.py
simulate_fiber(plan: FiberPlan, cfg: Config, rng) -> pd.DataFrame
_scenario_list(cfg: Config, rng) -> list
generate_dataset(cfg: Config, kaggle_csv: str | None=None) -> (retorno não anotado)
main() -> (retorno não anotado)

ml/simulator/scenarios.py
class StaticEvent(position_m: float, loss_db: float, reflect_db: float, kind: str)
class Anomaly(type: str, position_m: float, curve: np.ndarray, reflect_start: float, reflect_end: float)
class FiberPlan(fiber_id: str, scenario: str, length_km: float, atten_db_km: float, static: List[StaticEvent], snr_base: float, pulse_ns: int, seasonal_amp: float, seasonal_phase: float, anomaly: Optional[Anomaly]=None, failure_day: Optional[int]=None, failure_mode: Optional[str]=None, cut_position_m: Optional[float]=None)
_static_events(cfg: Config, rng, length_m: float) -> List[StaticEvent]
plan_fiber(fiber_id: str, scenario: str, cfg: Config, rng) -> FiberPlan

ml/simulator/windows.py
attach_windows(df: pd.DataFrame, kaggle_csv: str, rng) -> pd.DataFrame

tests/test_api.py
_override(**kw)
teardown_function()
test_health()
test_meta_sintetico_mostra_aviso_e_dataset()
test_meta_real_nao_tem_aviso()
test_meta_sem_ficheiro_dá_dica(tmp_path)
test_cors_permite_o_front_local()

tests/test_fibers.py
_write(tmp_path, n_fibers, seed=3, n_days=60)
api(tmp_path)
test_colunas_da_base_seguem_o_contrato_do_simulador()
test_lista_todas_as_fibras_ordenadas_pela_maior_subida_de_perda(api)
test_paginacao(api)
test_filtros(api)
test_detalhe_e_404(api)
test_medicoes_em_ordem_cronologica_sem_campos_proibidos_nem_nan(api)
test_limit_devolve_as_mais_recentes_e_intervalo_de_datas(api)
test_meta_usa_a_base_e_o_json_do_simulador(api)
test_base_e_reconstruida_quando_o_csv_e_regenerado(api, tmp_path)
test_fonte_real_sem_dados_devolve_lista_vazia(tmp_path)

tests/test_risk.py
serie(vals, types=None)
avalia(vals, types=None)
test_fibra_saudavel_com_ruido_e_baixa()
test_evento_anomalo_mas_estavel_nao_e_risco()
test_perda_a_subir_devagar_e_medio()
test_perto_do_limite_e_a_subir_e_alto_com_dias_previstos()
test_limite_atingido_ou_corte_e_falha()
test_escuta_nao_e_degradacao_progressiva()
test_degradacao_reparada_volta_a_baixo()
test_escaloes_do_score_sao_coerentes()
api(tmp_path)
test_lista_vem_por_risco_e_com_contagens(api)
test_filtro_por_nivel(api)
test_fibras_que_falharam_na_janela_sao_marcadas_como_falhadas(api)
test_nenhuma_fibra_saudavel_sai_como_alta_ou_falhada(api)
test_risco_de_uma_fibra(api)
test_alertas_ordenados_e_dentro_da_janela(api)
test_falhas_recentes_geram_alerta_critico_e_antigas_nao(api)
test_janela_e_severidade_nos_alertas(api)
test_sem_dados_alertas_vazios(tmp_path)

tests/test_simulator.py
_df()
test_colunas_do_contrato()
test_reproduzivel_com_a_mesma_seed()
test_nenhuma_medicao_depois_da_falha()
test_rotulos_consistentes_com_o_horizonte()
test_fibras_sem_falha_nunca_tem_rotulo_positivo()
test_ha_positivos_e_negativos_e_valores_validos()
```

### Transcrição integral: `backend/app/schemas.py`

```python
"""
Modelos de dados da API (o que o front recebe). Estes modelos geram o OpenAPI em /docs,
que serve de contrato para o painel (v0).

Regras:
- Nada de colunas `gt_*` nem do alvo `failure_within_h`: são só para treino/avaliação.
- Valores em falta aparecem como `null` (nunca NaN).
"""
from __future__ import annotations

from datetime import datetime
from typing import Dict, List, Literal, Optional

from pydantic import BaseModel, Field

EventType = Literal["normal", "fiber_tapping", "bad_splice", "bending_event", "dirty_connector", "fiber_cut"]
RiskLevel = Literal["low", "medium", "high", "failed"]
RiskMethod = Literal["rules", "ml_model"]
Severity = Literal["critical", "high", "medium"]
AlertKind = Literal["failure", "high_risk", "medium_risk", "tapping"]


# ----------------------------- sistema -----------------------------
class DatasetInfo(BaseModel):
    n_fibers: int
    n_rows: int
    start_date: str = Field(description="Primeira data com medições (AAAA-MM-DD).")
    end_date: str = Field(description="Última data com medições (AAAA-MM-DD).")
    # Só existem para dados simulados (no real ficam null até haver registo de avarias):
    n_fibers_with_failure: Optional[int] = None
    positive_rate: Optional[float] = Field(None, description="Fracção de medições com falha nos próximos H dias.")
    horizon_days: Optional[int] = Field(None, description="H: horizonte da previsão, em dias.")


class MetaResponse(BaseModel):
    app: str
    version: str
    data_source: Literal["synthetic", "real"]
    is_simulated: bool = Field(description="Se true, o painel deve mostrar o banner de dados simulados.")
    warning: Optional[str] = Field(None, description="Texto do banner (null quando os dados são reais).")
    data_available: bool
    dataset: Optional[DatasetInfo] = None
    hint: Optional[str] = None


# ----------------------------- fibras -----------------------------
class Measurement(BaseModel):
    timestamp: datetime
    wavelength_nm: int
    pulse_ns: int
    snr_db: float
    total_loss_db: float = Field(description="Perda total do enlace (dB).")
    delta_loss_db: float = Field(description="Perda total menos a perda de referência da fibra (dB). Sobe quando a fibra degrada.")
    n_events: int
    max_event_loss_db: float
    max_reflectance_db: Optional[float] = Field(None, description="Null se nenhum evento foi detectado.")
    event_position_m: float
    event_type: EventType = Field(description="Tipo do evento dominante; 'normal' se não há anomalia.")


class RiskInfo(BaseModel):
    score: float = Field(ge=0, le=1, description=(
        "Índice de risco 0–1. Com method='rules' NÃO é uma probabilidade calibrada, serve para ordenar. "
        "Com method='ml_model' passa a ser a probabilidade prevista de falha nos próximos horizon_days."))
    level: RiskLevel = Field(description="failed = a fibra já falhou; high/medium/low = risco de falhar.")
    method: RiskMethod = Field(description="Como foi calculado. O formato é igual nos dois casos.")
    horizon_days: int = Field(description="H: janela da previsão, em dias.")
    reasons: List[str] = Field(description="Porquê deste nível, em português, para mostrar ao técnico.")


class RiskMetrics(BaseModel):
    current_event_loss_db: float = Field(description="Perda actual do pior evento (mediana das últimas medições).")
    slope_db_per_day: Optional[float] = Field(None, description="Tendência da perda nos últimos 14 dias; null se faltam dados.")
    days_to_threshold: Optional[float] = Field(None, description="Dias até cruzar o limite de falha se o ritmo se mantiver; null se a perda não está a subir.")


class RiskDetail(RiskInfo):
    fiber_id: str
    as_of: datetime = Field(description="Data da última medição considerada.")
    fail_loss_db: float = Field(description="Limite de falha usado (dB).")
    metrics: RiskMetrics


class FiberSummary(BaseModel):
    fiber_id: str = Field(examples=["F001"])
    fiber_length_km: float
    n_measurements: int
    first_timestamp: datetime
    last_timestamp: datetime
    baseline_loss_db: float = Field(description="Perda de referência: mediana das primeiras medições da fibra.")
    last: Measurement = Field(description="Última medição da fibra.")
    risk: Optional[RiskInfo] = None


class FiberList(BaseModel):
    total: int = Field(description="Total de fibras que cumprem os filtros (antes da paginação).")
    counts: Dict[str, int] = Field(description="Fibras por nível de risco em TODO o dataset (ignora filtros): low, medium, high, failed.")
    items: List[FiberSummary]


class MeasurementsResponse(BaseModel):
    fiber_id: str
    baseline_loss_db: float
    total: int = Field(description="Medições no intervalo pedido (antes de aplicar `limit`).")
    items: List[Measurement] = Field(description="Ordem cronológica. Com `limit`, vêm as mais recentes.")


# ----------------------------- alertas -----------------------------
class Alert(BaseModel):
    id: str = Field(examples=["F012:high_risk:2026-06-29"])
    fiber_id: str
    kind: AlertKind
    severity: Severity
    message: str
    timestamp: datetime = Field(description="Quando: última medição (ou início do evento, no caso de escuta).")
    risk_score: float
    event_type: EventType


class AlertList(BaseModel):
    as_of: datetime = Field(description="Última medição de todo o dataset (o 'agora' do painel).")
    window_days: int
    total: int
    items: List[Alert] = Field(description="Do mais grave para o menos grave.")
```

### Transcrição integral: `backend/app/config.py`

```python
"""
Configuração da API.

Os valores vêm de variáveis de ambiente ou do ficheiro backend/.env (ver .env.example).
O mais importante: DATA_SOURCE decide se o sistema trabalha com dados simulados ou reais.
Trocar de "synthetic" para "real" é a única mudança de configuração necessária quando
os dados reais chegarem (o resto do sistema lê o mesmo contrato de dados).
"""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Literal, Optional

from pydantic_settings import BaseSettings, SettingsConfigDict

# backend/app/config.py -> parents[0]=app, [1]=backend, [2]=raiz do projecto
BACKEND_DIR = Path(__file__).resolve().parents[1]
PROJECT_ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=BACKEND_DIR / ".env", extra="ignore")

    app_name: str = "OTDR Predict API"
    app_version: str = "0.1.0"

    # "synthetic" = dados simulados | "real" = dados de laboratório/operadora
    data_source: Literal["synthetic", "real"] = "synthetic"

    # CORS: origens do front autorizadas (separadas por vírgulas)
    cors_origins: str = "http://localhost:3000,http://127.0.0.1:3000"
    cors_origin_regex: Optional[str] = None

    # Pasta de dados (None = <raiz>/data)
    data_dir: Optional[Path] = None

    # Nº de primeiras medições de cada fibra usadas para definir a sua perda de referência (baseline).
    # delta_loss_db = perda actual - baseline.
    baseline_window: int = 10

    # Risco e alertas
    fail_loss_db: float = 3.0         # perda de um evento a partir da qual há falha de serviço (igual ao simulador)
    default_horizon_days: int = 7     # H, quando o dataset não o indica (dados reais)
    alert_window_days: int = 14       # só há alertas para fibras medidas nos últimos N dias do dataset

    # ---------- derivados ----------
    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def is_simulated(self) -> bool:
        return self.data_source == "synthetic"

    @property
    def data_path(self) -> Path:
        return self.data_dir or (PROJECT_ROOT / "data")

    @property
    def synthetic_csv(self) -> Path:
        return self.data_path / "synthetic" / "synthetic_measurements.csv"

    @property
    def synthetic_meta(self) -> Path:
        return self.data_path / "synthetic" / "synthetic_meta.json"

    @property
    def horizon_days(self) -> int:
        """H da previsão: o do simulador (synthetic_meta.json) ou o valor por defeito."""
        if self.data_source == "synthetic" and self.synthetic_meta.exists():
            try:
                cfg = json.loads(self.synthetic_meta.read_text(encoding="utf-8")).get("config", {})
                return int(cfg.get("horizon_days", self.default_horizon_days))
            except (ValueError, OSError):
                pass
        return self.default_horizon_days

    @property
    def db_path(self) -> Path:
        """Base SQLite da fonte activa (data/synthetic/otdr.sqlite ou data/real/otdr.sqlite)."""
        return self.data_path / self.data_source / "otdr.sqlite"

    @property
    def real_dir(self) -> Path:
        return self.data_path / "real"

    @property
    def artifacts_dir(self) -> Path:
        return BACKEND_DIR / "ml" / "artifacts"


@lru_cache
def get_settings() -> Settings:
    return Settings()
```

### Transcrição integral: `backend/app/main.py`

```python
"""
API do OTDR Predict (FastAPI).

Correr (a partir de backend/):
    uvicorn app.main:app --reload --port 8000
Documentação interactiva: http://localhost:8000/docs

Rotas: /health, /meta, /fibers, /fibers/{id}, /fibers/{id}/measurements, /fibers/{id}/risk, /alerts.
Ainda por fazer: importação de medições (app/routes/ingest.py).
"""
from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import get_settings
from .routes import alerts, fibers, meta, risk

_settings = get_settings()

app = FastAPI(
    title=_settings.app_name,
    version=_settings.app_version,
    description="Diagnóstico de eventos e previsão de falhas em fibra óptica a partir de medições OTDR.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=_settings.cors_origin_list,
    allow_origin_regex=_settings.cors_origin_regex,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(meta.router)
app.include_router(fibers.router)
app.include_router(risk.router)
app.include_router(alerts.router)


@app.get("/health", tags=["sistema"])
def health():
    """Verificação rápida de que a API está de pé."""
    return {"status": "ok"}
```

### Transcrição integral: `backend/ml/models/baseline.py`

```python
"""
Referência de risco por REGRAS (limiares + tendência). Sem IA.

Serve para duas coisas:
1. Dar já um risco ao painel, até o modelo treinado estar ligado (o formato da resposta não muda).
2. Ser o ponto de comparação do modelo de IA na tese (hipótese: a IA faz melhor do que regras fixas).

Ideia: olhar para a perda do pior evento da fibra, ver se está a subir e, se estiver, estimar
em quantos dias cruzaria o limite de falha. Não é uma probabilidade calibrada: é um índice 0–1
cujos escalões (baixo/médio/alto/falhou) vêm de regras explicáveis (ver `reasons`).
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional

import numpy as np
import pandas as pd

METHOD = "rules"


@dataclass(frozen=True)
class RuleParams:
    smooth_n: int = 3               # perda actual = mediana das últimas N medições (tira ruído)
    trend_days: int = 14            # janela da tendência
    min_trend_points: int = 5
    min_slope_db_day: float = 0.01  # abaixo disto não se considera "a subir"
    anomaly_loss_db: float = 0.30   # acima disto o evento já é anómalo (igual ao simulador)
    high_fraction: float = 0.8      # perda >= 80% do limite de falha e a subir => alto
    medium_horizons: float = 3.0    # cruzar o limite em até 3×H dias => médio
    failure_tolerance_db: float = 0.10  # incerteza de medição ao comparar com o limite de falha


def _n(x: float, d: int = 2) -> str:
    return f"{x:.{d}f}".replace(".", ",")


def _days(d: float) -> str:
    if d < 1:
        return "menos de 1 dia"
    r = int(round(d))
    return "1 dia" if r == 1 else f"{r} dias"


def assess_fiber(f: pd.DataFrame, horizon_days: int, fail_loss_db: float,
                 p: RuleParams = RuleParams()) -> dict:
    """`f`: medições de UMA fibra, ordenadas por data (colunas do contrato de dados)."""
    ev = f["max_event_loss_db"].to_numpy(dtype=float)
    t = (f["timestamp"] - f["timestamp"].iloc[0]).dt.total_seconds().to_numpy() / 86400.0
    types = f["event_type"].to_numpy()
    last_type = str(types[-1])
    last_ts = f["timestamp"].iloc[-1]

    cur = float(np.median(ev[-p.smooth_n:]))
    last_loss = float(ev[-1])

    # tendência (dB/dia) nos últimos `trend_days` dias
    slope: Optional[float] = None
    recent = t >= t[-1] - p.trend_days
    if recent.sum() >= p.min_trend_points and np.ptp(t[recent]) > 0:
        slope = float(np.polyfit(t[recent], ev[recent], 1)[0])
    rising = slope is not None and slope >= p.min_slope_db_day
    days_to_fail: Optional[float] = None
    if rising and cur < fail_loss_db:
        days_to_fail = (fail_loss_db - cur) / slope

    # desde quando o evento actual dura
    event_since = None
    if last_type != "normal":
        i = len(types) - 1
        while i > 0 and types[i - 1] == last_type:
            i -= 1
        event_since = f["timestamp"].iloc[i]

    failed = last_type == "fiber_cut" or last_loss >= fail_loss_db - p.failure_tolerance_db
    level_part = float(np.clip(cur / fail_loss_db, 0, 1))
    time_part = 0.0 if days_to_fail is None else float(np.clip(1 - days_to_fail / (p.medium_horizons * horizon_days), 0, 1))
    raw = max(level_part, time_part)
    reasons: List[str] = []

    if failed:
        level, score = "failed", 1.0
        reasons.append("A última medição indica corte da fibra." if last_type == "fiber_cut" else
                       f"A perda do evento ({_n(last_loss)} dB) atingiu o limite de falha ({_n(fail_loss_db, 1)} dB).")
    elif last_type == "fiber_tapping":
        level, score = "low", min(raw, 0.34)
        reasons.append("Evento do tipo escuta (degrau súbito): não é degradação progressiva, ver alerta de segurança.")
    else:
        near_limit = rising and cur >= p.high_fraction * fail_loss_db
        soon = days_to_fail is not None and days_to_fail <= horizon_days
        medium_soon = days_to_fail is not None and days_to_fail <= p.medium_horizons * horizon_days
        if soon or near_limit:
            level, score = "high", float(np.clip(max(raw, 0.7), 0.7, 0.99))
            if days_to_fail is not None:
                reasons.append(f"A perda sobe {_n(slope, 3)} dB/dia e deve atingir o limite de falha "
                               f"({_n(fail_loss_db, 1)} dB) em cerca de {_days(days_to_fail)}.")
            reasons.append(f"Perda do evento em {_n(cur)} dB, perto do limite de falha ({_n(fail_loss_db, 1)} dB).")
        elif medium_soon or (rising and cur >= p.anomaly_loss_db):
            level, score = "medium", float(np.clip(raw, 0.35, 0.69))
            reasons.append(f"A perda do evento ({_n(cur)} dB) está a subir {_n(slope, 3)} dB/dia.")
            if medium_soon:
                reasons.append(f"Mantendo o ritmo, atinge o limite de falha em cerca de {_days(days_to_fail)}.")
        else:
            level, score = "low", min(raw, 0.34)
            reasons.append("Sem sinais de degradação progressiva." if cur < p.anomaly_loss_db else
                           f"Evento anómalo estável ({_n(cur)} dB), sem tendência de subida.")

    return {
        "fiber_id": str(f["fiber_id"].iloc[0]),
        "risk_score": round(score, 3),
        "risk_level": level,
        "method": METHOD,
        "reasons": reasons,
        "metrics": {
            "current_event_loss_db": round(cur, 3),
            "slope_db_per_day": None if slope is None else round(slope, 4),
            "days_to_threshold": None if days_to_fail is None else round(days_to_fail, 1),
        },
        "last_timestamp": last_ts,
        "last_event_type": last_type,
        "event_since": event_since,
    }


def assess_all(df: pd.DataFrame, horizon_days: int, fail_loss_db: float,
               p: RuleParams = RuleParams()) -> Dict[str, dict]:
    """Avalia todas as fibras. `df` tem de estar ordenado por fibra e data (como em db.load_measurements)."""
    return {fid: assess_fiber(g, horizon_days, fail_loss_db, p) for fid, g in df.groupby("fiber_id", sort=True)}
```

### Transcrição integral: `backend/ml/simulator/params.py`

```python
"""
Parâmetros e PRESSUPOSTOS do simulador.

Tudo o que está aqui é ASSUMIDO (valores típicos de literatura/prática), não medido.
Serve para demonstrar o método. Quando houver dados reais, estes valores devem ser
revistos com a Eng. Alda e, se possível, calibrados com medições reais.
"""
from __future__ import annotations

from dataclasses import dataclass, field


def _default_weights() -> dict:
    # Proporção de fibras por cenário (soma = 1.0)
    return {
        "healthy": 0.35,                      # sem anomalias, nunca falha
        "stable_event": 0.15,                 # tem um evento estável (parece falha, mas não piora)
        "tapping": 0.05,                      # degrau súbito (escuta), não é falha de serviço
        "degrade_repaired": 0.10,             # degrada mas é reparada antes de falhar
        "bend_to_failure": 0.10,              # curvatura que piora até falhar
        "dirty_connector_to_failure": 0.08,   # conector sujo que piora até falhar
        "bad_splice_to_failure": 0.09,        # emenda má que piora por degraus até falhar
        "sudden_cut": 0.08,                   # corte súbito, SEM sinais prévios (imprevisível)
    }


@dataclass(frozen=True)
class Config:
    # --- Geral ---
    seed: int = 42
    n_fibers: int = 200
    n_days: int = 180                 # janela de observação (1 medição/dia)
    horizon_days: int = 7             # H: "vai falhar nos próximos H dias?"
    start_date: str = "2026-01-01"
    measure_hour: int = 3
    missing_rate: float = 0.03        # dias sem medição
    tail_days: int = 30               # a falha pode ocorrer até 30 dias depois da janela
                                      # (os rótulos continuam correctos no fim da janela)

    # --- Fibra saudável ---
    wavelength_nm: int = 1650         # comprimento de onda de monitorização (como no dataset dela)
    atten_db_km: tuple = (0.25, 0.30)
    length_km: tuple = (2.0, 25.0)
    n_connectors: tuple = (2, 4)
    n_splices: tuple = (1, 4)
    connector_loss_db: tuple = (0.10, 0.25)
    splice_loss_db: tuple = (0.02, 0.10)
    connector_reflect_db: tuple = (-55.0, -45.0)
    splice_reflect_db: float = -70.0  # emenda: praticamente não reflecte
    seasonal_amp_db: tuple = (0.01, 0.05)   # variação sazonal (temperatura)

    # --- Limiares ---
    detection_loss_db: float = 0.05   # o OTDR só "vê" eventos acima disto
    anomaly_loss_db: float = 0.30     # acima disto o evento conta como anómalo (event_type != normal)
    fail_loss_db: float = 3.0         # perda de um evento a partir da qual há falha de serviço
    cut_loss_db: float = 40.0         # corte: sinal perdido (satura o alcance do OTDR)
    cut_reflect_db: float = -14.0     # reflexão de Fresnel na face partida
    dirty_reflect_end_db: float = -25.0

    # --- Medição ---
    snr_base_db: tuple = (15.0, 30.0)
    snr_daily_std: float = 1.5
    loss_noise_k: float = 0.5         # sigma_perda = k * 10^(-SNR/20)
    position_noise_m: float = 1.0
    pulse_widths_ns: tuple = (10, 30, 100)
    pulse_change_prob: float = 0.05   # medições feitas com outra largura de pulso
    pulse_bias_std_db: float = 0.04   # ...e que introduzem um pequeno desvio

    # --- Degradação ---
    degrade_days: tuple = (20, 90)    # duração da degradação até à falha

    weights: dict = field(default_factory=_default_weights)
```

### Transcrição integral: `backend/app/routes/risk.py`

```python
"""GET /fibers/{id}/risk — risco de falha de uma fibra, com os motivos e as métricas."""
from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException

from ..deps import Assessments, get_assessments
from ..schemas import RiskDetail

router = APIRouter(tags=["risco"])


@router.get("/fibers/{fiber_id}/risk", response_model=RiskDetail)
def fiber_risk(fiber_id: str, a: Optional[Assessments] = Depends(get_assessments)):
    """
    Hoje usa a referência por regras (`method` = "rules"). Quando o modelo treinado estiver ligado,
    `method` passa a "ml_model" e o formato da resposta não muda.
    """
    r = a.by_fiber.get(fiber_id) if a is not None else None
    if r is None:
        raise HTTPException(status_code=404, detail=f"Fibra '{fiber_id}' não encontrada.")
    return RiskDetail(
        fiber_id=fiber_id, score=r["risk_score"], level=r["risk_level"], method=r["method"],
        horizon_days=a.horizon_days, reasons=r["reasons"], as_of=r["last_timestamp"],
        fail_loss_db=a.fail_loss_db, metrics=r["metrics"],
    )
```

## Passo 3 — Dados

### CSV sintético

Arquivo: `data/synthetic/synthetic_measurements.csv`; 3.062.925 bytes, 31.012 linhas de dados e 16 colunas. As contagens foram calculadas lendo o CSV completo com pandas.

Dtypes observados:

| Coluna | dtype |
|---|---|
| `fiber_id` | object |
| `timestamp` | object |
| `fiber_length_km` | float64 |
| `wavelength_nm` | int64 |
| `pulse_ns` | int64 |
| `snr_db` | float64 |
| `total_loss_db` | float64 |
| `n_events` | int64 |
| `max_event_loss_db` | float64 |
| `max_reflectance_db` | float64 |
| `event_position_m` | float64 |
| `event_type` | object |
| `failure_within_h` | int64 |
| `gt_scenario` | object |
| `gt_days_to_failure` | float64 |
| `gt_is_failure_row` | int64 |

`head(8)` integral (CSV, incluindo cabeçalho):

```csv
fiber_id,timestamp,fiber_length_km,wavelength_nm,pulse_ns,snr_db,total_loss_db,n_events,max_event_loss_db,max_reflectance_db,event_position_m,event_type,failure_within_h,gt_scenario,gt_days_to_failure,gt_is_failure_row
F001,2026-01-01T03:00:00,13.29,1650,10,27.9,4.669,4,0.236,-46.4,547.4,normal,0,dirty_connector_to_failure,128.0,0
F001,2026-01-02T03:00:00,13.29,1650,10,23.8,4.698,4,0.201,-46.4,547.8,normal,0,dirty_connector_to_failure,127.0,0
F001,2026-01-03T03:00:00,13.29,1650,10,26.0,4.701,6,0.188,-46.4,546.1,normal,0,dirty_connector_to_failure,126.0,0
F001,2026-01-04T03:00:00,13.29,1650,100,23.5,4.658,4,0.231,-46.0,547.1,normal,0,dirty_connector_to_failure,125.0,0
F001,2026-01-05T03:00:00,13.29,1650,10,24.3,4.679,4,0.210,-46.1,547.0,normal,0,dirty_connector_to_failure,124.0,0
F001,2026-01-06T03:00:00,13.29,1650,10,28.6,4.639,5,0.247,-46.7,549.0,normal,0,dirty_connector_to_failure,123.0,0
F001,2026-01-07T03:00:00,13.29,1650,10,27.9,4.659,4,0.261,-46.3,549.1,normal,0,dirty_connector_to_failure,122.0,0
F001,2026-01-09T03:00:00,13.29,1650,10,25.5,4.687,5,0.199,-46.4,545.5,normal,0,dirty_connector_to_failure,120.0,0
```

`describe()` completo para as colunas numéricas (pandas default; `count, mean, std, min, 25%, 50%, 75%, max`):

| Estatística | fiber_length_km | wavelength_nm | pulse_ns | snr_db | total_loss_db | n_events | max_event_loss_db | max_reflectance_db | event_position_m | failure_within_h | gt_days_to_failure | gt_is_failure_row |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| count | 31012 | 31012 | 31012 | 31012 | 31012 | 31012 | 31012 | 31011 | 31012 | 31012 | 8305 | 31012 |
| mean | 12.564359 | 1650 | 48.191023 | 22.603063 | 4.389670 | 4.687153 | 0.428357 | -46.222943 | 6915.664540 | 0.014414 | 75.326550 | 0.001806 |
| std | 6.826402 | 0 | 37.979217 | 4.752311 | 2.117862 | 1.419139 | 0.942015 | 4.171172 | 5720.194800 | 0.119191 | 49.326415 | 0.042456 |
| min | 2.010000 | 1650 | 10 | 10.2 | 0.929 | 0 | 0 | -70.6 | 139.4 | 0 | 0 | 0 |
| 25% | 6.450000 | 1650 | 10 | 18.5 | 2.694 | 4 | 0.206 | -48.4 | 2403.3 | 0 | 34 | 0 |
| 50% | 12.130000 | 1650 | 30 | 22.6 | 4.264 | 5 | 0.246 | -46.7 | 5023.85 | 0 | 69 | 0 |
| 75% | 18.200000 | 1650 | 100 | 26.8 | 5.835 | 6 | 0.430 | -45.5 | 10190.1 | 0 | 111 | 0 |
| max | 24.920000 | 1650 | 100 | 34.4 | 46.599 | 9 | 40 | -13.2 | 23370 | 1 | 206 | 1 |

Resumo calculado do CSV:

- Fibras: 200.
- Fibras com pelo menos uma linha `failure_within_h=1`: 59.
- Linhas positivas: 447 / 31.012 = 1,4413775% (metadata arredonda para 0,0144).
- Datas textuais mínima/máxima: `2026-01-01T03:00:00` a `2026-06-29T03:00:00`.
- Medições por fibra: mínimo 13, mediana 174, máximo 180. Os dias sem medição decorrem do `missing_rate=0.03`.
- Linhas com `gt_is_failure_row=1`: 56; fibras distintas com falha dentro dos 180 dias: 56.

#### 70 planeadas versus falhas observadas

O metadata diz `n_fibers_with_failure=70`. Isso é calculado em `generate.py` com `gt_days_to_failure.notna().any()`: significa que o cenário planeja uma falha em algum ponto no intervalo observado **ou na cauda adicional**, não que a falha ocorreu nos primeiros 180 dias. São 56 falhas observadas e 14 planejadas depois do fim da janela. As 14 fibras com falha futura fora da janela são: `F009`, `F045`, `F056`, `F057`, `F098`, `F111`, `F113`, `F120`, `F131`, `F133`, `F136`, `F145`, `F153`, `F162`.

O horizonte de rótulo é H=7 dias. Três fibras sem linha de falha observada dentro da janela (`F111`, `F120`, `F145`) ainda têm rótulos positivos porque a falha planejada ocorre dentro de sete dias após a última medição observada. Logo: 56 falhas observadas; 59 fibras que recebem ao menos um positivo; 70 com falha planejada em qualquer ponto da janela + tail. São métricas diferentes.

Por cenário, fibras / falhas observadas / fibras com rótulo positivo:

| Cenário | Fibras | Falha observada | Fibras positivas |
|---|---:|---:|---:|
| `bad_splice_to_failure` | 18 | 13 | 15 |
| `bend_to_failure` | 20 | 16 | 16 |
| `degrade_repaired` | 20 | 0 | 0 |
| `dirty_connector_to_failure` | 16 | 13 | 14 |
| `healthy` | 70 | 0 | 0 |
| `stable_event` | 30 | 0 | 0 |
| `sudden_cut` | 16 | 14 | 14 |
| `tapping` | 10 | 0 | 0 |

### Transcrição integral: `data/synthetic/synthetic_meta.json`

```json
{
  "data_source": "synthetic",
  "warning": "Dados simulados: demonstram o método, não o desempenho em redes reais.",
  "n_fibers": 200,
  "n_rows": 31012,
  "n_fibers_with_failure": 70,
  "positive_rate": 0.0144,
  "scenario_counts": {
    "bad_splice_to_failure": 18,
    "bend_to_failure": 20,
    "degrade_repaired": 20,
    "dirty_connector_to_failure": 16,
    "healthy": 70,
    "stable_event": 30,
    "sudden_cut": 16,
    "tapping": 10
  },
  "config": {
    "seed": 42,
    "n_fibers": 200,
    "n_days": 180,
    "horizon_days": 7,
    "start_date": "2026-01-01",
    "measure_hour": 3,
    "missing_rate": 0.03,
    "tail_days": 30,
    "wavelength_nm": 1650,
    "atten_db_km": [
      0.25,
      0.3
    ],
    "length_km": [
      2.0,
      25.0
    ],
    "n_connectors": [
      2,
      4
    ],
    "n_splices": [
      1,
      4
    ],
    "connector_loss_db": [
      0.1,
      0.25
    ],
    "splice_loss_db": [
      0.02,
      0.1
    ],
    "connector_reflect_db": [
      -55.0,
      -45.0
    ],
    "splice_reflect_db": -70.0,
    "seasonal_amp_db": [
      0.01,
      0.05
    ],
    "detection_loss_db": 0.05,
    "anomaly_loss_db": 0.3,
    "fail_loss_db": 3.0,
    "cut_loss_db": 40.0,
    "cut_reflect_db": -14.0,
    "dirty_reflect_end_db": -25.0,
    "snr_base_db": [
      15.0,
      30.0
    ],
    "snr_daily_std": 1.5,
    "loss_noise_k": 0.5,
    "position_noise_m": 1.0,
    "pulse_widths_ns": [
      10,
      30,
      100
    ],
    "pulse_change_prob": 0.05,
    "pulse_bias_std_db": 0.04,
    "degrade_days": [
      20,
      90
    ],
    "weights": {
      "healthy": 0.35,
      "stable_event": 0.15,
      "tapping": 0.05,
      "degrade_repaired": 0.1,
      "bend_to_failure": 0.1,
      "dirty_connector_to_failure": 0.08,
      "bad_splice_to_failure": 0.09,
      "sudden_cut": 0.08
    }
  }
}
```

### Dataset público

`data/raw/OTDR_data.csv` não existe. Colunas, número de linhas, duplicados e distribuição das oito classes pedidas: **NÃO VERIFICADO**. `windows.py` define seis códigos de classe para `event_type`, mas isso não permite concluir a composição do CSV público ausente.

## Passo 4 — API real

### Execução e resultado

Comando usado, a partir de `backend/`, sem reload e com bytecode desativado:

```bash
PYTHONDONTWRITEBYTECODE=1 ../.venv/bin/python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

O processo iniciou normalmente. Foram consultados todos os endpoints abaixo; todos responderam HTTP 200. O servidor foi encerrado ao fim e `ss` confirmou a porta 8000 sem listener. A SQLite existente era mais recente que o CSV antes das consultas.

### Respostas JSON completas

#### `GET /health` — HTTP 200

```json
{
  "status": "ok"
}
```

#### `GET /meta` — HTTP 200

```json
{
  "app": "OTDR Predict API",
  "version": "0.1.0",
  "data_source": "synthetic",
  "is_simulated": true,
  "warning": "Dados simulados – demonstração. Os resultados mostram que o método funciona, não o desempenho em redes reais.",
  "data_available": true,
  "dataset": {
    "n_fibers": 200,
    "n_rows": 31012,
    "start_date": "2026-01-01",
    "end_date": "2026-06-29",
    "n_fibers_with_failure": 70,
    "positive_rate": 0.0144,
    "horizon_days": 7
  },
  "hint": null
}
```

#### `GET /fibers?limit=2` — HTTP 200

```json
{
  "total": 200,
  "counts": {
    "low": 135,
    "medium": 7,
    "high": 1,
    "failed": 57
  },
  "items": [
    {
      "fiber_id": "F172",
      "fiber_length_km": 21.87,
      "n_measurements": 17,
      "first_timestamp": "2026-01-01T03:00:00",
      "last_timestamp": "2026-01-17T03:00:00",
      "baseline_loss_db": 6.1105,
      "last": {
        "timestamp": "2026-01-17T03:00:00",
        "wavelength_nm": 1650,
        "pulse_ns": 100,
        "snr_db": 18.1,
        "total_loss_db": 46.169,
        "delta_loss_db": 40.058499999999995,
        "n_events": 2,
        "max_event_loss_db": 40.0,
        "max_reflectance_db": -14.2,
        "event_position_m": 11605.1,
        "event_type": "fiber_cut"
      },
      "risk": {
        "score": 1.0,
        "level": "failed",
        "method": "rules",
        "horizon_days": 7,
        "reasons": [
          "A última medição indica corte da fibra."
        ]
      }
    },
    {
      "fiber_id": "F107",
      "fiber_length_km": 10.34,
      "n_measurements": 140,
      "first_timestamp": "2026-01-01T03:00:00",
      "last_timestamp": "2026-05-23T03:00:00",
      "baseline_loss_db": 3.0845000000000002,
      "last": {
        "timestamp": "2026-05-23T03:00:00",
        "wavelength_nm": 1650,
        "pulse_ns": 10,
        "snr_db": 13.7,
        "total_loss_db": 43.115,
        "delta_loss_db": 40.0305,
        "n_events": 1,
        "max_event_loss_db": 40.0,
        "max_reflectance_db": -13.8,
        "event_position_m": 1816.1,
        "event_type": "fiber_cut"
      },
      "risk": {
        "score": 1.0,
        "level": "failed",
        "method": "rules",
        "horizon_days": 7,
        "reasons": [
          "A última medição indica corte da fibra."
        ]
      }
    }
  ]
}
```

#### `GET /fibers/F001` — HTTP 200

```json
{
  "fiber_id": "F001",
  "fiber_length_km": 13.29,
  "n_measurements": 126,
  "first_timestamp": "2026-01-01T03:00:00",
  "last_timestamp": "2026-05-09T03:00:00",
  "baseline_loss_db": 4.6745,
  "last": {
    "timestamp": "2026-05-09T03:00:00",
    "wavelength_nm": 1650,
    "pulse_ns": 10,
    "snr_db": 25.9,
    "total_loss_db": 7.761,
    "delta_loss_db": 3.0865,
    "n_events": 5,
    "max_event_loss_db": 3.054,
    "max_reflectance_db": -25.8,
    "event_position_m": 3418.7,
    "event_type": "dirty_connector"
  },
  "risk": {
    "score": 1.0,
    "level": "failed",
    "method": "rules",
    "horizon_days": 7,
    "reasons": [
      "A perda do evento (3,05 dB) atingiu o limite de falha (3,0 dB)."
    ]
  }
}
```

#### `GET /fibers/F001/measurements?limit=3` — HTTP 200

```json
{
  "fiber_id": "F001",
  "baseline_loss_db": 4.6745,
  "total": 126,
  "items": [
    {
      "timestamp": "2026-05-07T03:00:00",
      "wavelength_nm": 1650,
      "pulse_ns": 10,
      "snr_db": 25.6,
      "total_loss_db": 7.329,
      "delta_loss_db": 2.6544999999999996,
      "n_events": 5,
      "max_event_loss_db": 2.682,
      "max_reflectance_db": -27.3,
      "event_position_m": 3417.0,
      "event_type": "dirty_connector"
    },
    {
      "timestamp": "2026-05-08T03:00:00",
      "wavelength_nm": 1650,
      "pulse_ns": 10,
      "snr_db": 28.7,
      "total_loss_db": 7.466,
      "delta_loss_db": 2.7915,
      "n_events": 5,
      "max_event_loss_db": 2.746,
      "max_reflectance_db": -27.7,
      "event_position_m": 3417.4,
      "event_type": "dirty_connector"
    },
    {
      "timestamp": "2026-05-09T03:00:00",
      "wavelength_nm": 1650,
      "pulse_ns": 10,
      "snr_db": 25.9,
      "total_loss_db": 7.761,
      "delta_loss_db": 3.0865,
      "n_events": 5,
      "max_event_loss_db": 3.054,
      "max_reflectance_db": -25.8,
      "event_position_m": 3418.7,
      "event_type": "dirty_connector"
    }
  ]
}
```

#### `GET /fibers/F001/risk` — HTTP 200

```json
{
  "score": 1.0,
  "level": "failed",
  "method": "rules",
  "horizon_days": 7,
  "reasons": [
    "A perda do evento (3,05 dB) atingiu o limite de falha (3,0 dB)."
  ],
  "fiber_id": "F001",
  "as_of": "2026-05-09T03:00:00",
  "fail_loss_db": 3.0,
  "metrics": {
    "current_event_loss_db": 2.746,
    "slope_db_per_day": 0.1262,
    "days_to_threshold": 2.0
  }
}
```

#### `GET /alerts?limit=3` — HTTP 200

O query parameter `limit=3` foi enviado literalmente. É ignorado pelo endpoint; a resposta completa contém 15 itens.

```json
{
  "as_of": "2026-06-29T03:00:00",
  "window_days": 14,
  "total": 15,
  "items": [
    {
      "id": "F025:failure:2026-06-19",
      "fiber_id": "F025",
      "kind": "failure",
      "severity": "critical",
      "message": "F025: A última medição indica corte da fibra.",
      "timestamp": "2026-06-19T03:00:00",
      "risk_score": 1.0,
      "event_type": "fiber_cut"
    },
    {
      "id": "F026:failure:2026-06-18",
      "fiber_id": "F026",
      "kind": "failure",
      "severity": "critical",
      "message": "F026: A perda do evento (3,21 dB) atingiu o limite de falha (3,0 dB).",
      "timestamp": "2026-06-18T03:00:00",
      "risk_score": 1.0,
      "event_type": "dirty_connector"
    },
    {
      "id": "F038:failure:2026-06-15",
      "fiber_id": "F038",
      "kind": "failure",
      "severity": "critical",
      "message": "F038: A perda do evento (3,56 dB) atingiu o limite de falha (3,0 dB).",
      "timestamp": "2026-06-15T03:00:00",
      "risk_score": 1.0,
      "event_type": "bending_event"
    },
    {
      "id": "F057:failure:2026-06-29",
      "fiber_id": "F057",
      "kind": "failure",
      "severity": "critical",
      "message": "F057: A perda do evento (2,96 dB) atingiu o limite de falha (3,0 dB).",
      "timestamp": "2026-06-29T03:00:00",
      "risk_score": 1.0,
      "event_type": "bad_splice"
    },
    {
      "id": "F100:failure:2026-06-28",
      "fiber_id": "F100",
      "kind": "failure",
      "severity": "critical",
      "message": "F100: A perda do evento (3,15 dB) atingiu o limite de falha (3,0 dB).",
      "timestamp": "2026-06-28T03:00:00",
      "risk_score": 1.0,
      "event_type": "bad_splice"
    },
    {
      "id": "F139:failure:2026-06-25",
      "fiber_id": "F139",
      "kind": "failure",
      "severity": "critical",
      "message": "F139: A perda do evento (3,07 dB) atingiu o limite de falha (3,0 dB).",
      "timestamp": "2026-06-25T03:00:00",
      "risk_score": 1.0,
      "event_type": "bending_event"
    },
    {
      "id": "F157:failure:2026-06-28",
      "fiber_id": "F157",
      "kind": "failure",
      "severity": "critical",
      "message": "F157: A perda do evento (2,97 dB) atingiu o limite de falha (3,0 dB).",
      "timestamp": "2026-06-28T03:00:00",
      "risk_score": 1.0,
      "event_type": "bending_event"
    },
    {
      "id": "F120:high_risk:2026-06-29",
      "fiber_id": "F120",
      "kind": "high_risk",
      "severity": "high",
      "message": "F120: risco alto de falha nos próximos 7 dias (índice 0.81).",
      "timestamp": "2026-06-29T03:00:00",
      "risk_score": 0.808,
      "event_type": "dirty_connector"
    },
    {
      "id": "F162:medium_risk:2026-06-29",
      "fiber_id": "F162",
      "kind": "medium_risk",
      "severity": "medium",
      "message": "F162: risco médio, a perda está a subir (índice 0.64).",
      "timestamp": "2026-06-29T03:00:00",
      "risk_score": 0.644,
      "event_type": "dirty_connector"
    },
    {
      "id": "F056:medium_risk:2026-06-29",
      "fiber_id": "F056",
      "kind": "medium_risk",
      "severity": "medium",
      "message": "F056: risco médio, a perda está a subir (índice 0.56).",
      "timestamp": "2026-06-29T03:00:00",
      "risk_score": 0.561,
      "event_type": "bending_event"
    },
    {
      "id": "F131:medium_risk:2026-06-29",
      "fiber_id": "F131",
      "kind": "medium_risk",
      "severity": "medium",
      "message": "F131: risco médio, a perda está a subir (índice 0.48).",
      "timestamp": "2026-06-29T03:00:00",
      "risk_score": 0.481,
      "event_type": "bending_event"
    },
    {
      "id": "F098:medium_risk:2026-06-29",
      "fiber_id": "F098",
      "kind": "medium_risk",
      "severity": "medium",
      "message": "F098: risco médio, a perda está a subir (índice 0.43).",
      "timestamp": "2026-06-29T03:00:00",
      "risk_score": 0.435,
      "event_type": "bending_event"
    },
    {
      "id": "F009:medium_risk:2026-06-29",
      "fiber_id": "F009",
      "kind": "medium_risk",
      "severity": "medium",
      "message": "F009: risco médio, a perda está a subir (índice 0.36).",
      "timestamp": "2026-06-29T03:00:00",
      "risk_score": 0.363,
      "event_type": "bending_event"
    },
    {
      "id": "F136:medium_risk:2026-06-29",
      "fiber_id": "F136",
      "kind": "medium_risk",
      "severity": "medium",
      "message": "F136: risco médio, a perda está a subir (índice 0.35).",
      "timestamp": "2026-06-29T03:00:00",
      "risk_score": 0.35,
      "event_type": "bad_splice"
    },
    {
      "id": "F153:medium_risk:2026-06-29",
      "fiber_id": "F153",
      "kind": "medium_risk",
      "severity": "medium",
      "message": "F153: risco médio, a perda está a subir (índice 0.35).",
      "timestamp": "2026-06-29T03:00:00",
      "risk_score": 0.35,
      "event_type": "dirty_connector"
    }
  ]
}
```

#### Amostra de risco alto: `GET /fibers/F120/risk` — HTTP 200

```json
{
  "score": 0.808,
  "level": "high",
  "method": "rules",
  "horizon_days": 7,
  "reasons": [
    "A perda sobe 0,097 dB/dia e deve atingir o limite de falha (3,0 dB) em cerca de 6 dias.",
    "Perda do evento em 2,42 dB, perto do limite de falha (3,0 dB)."
  ],
  "fiber_id": "F120",
  "as_of": "2026-06-29T03:00:00",
  "fail_loss_db": 3.0,
  "metrics": {
    "current_event_loss_db": 2.423,
    "slope_db_per_day": 0.0969,
    "days_to_threshold": 6.0
  }
}
```

#### Amostra de risco falhado: `GET /fibers/F172/risk` — HTTP 200

```json
{
  "score": 1.0,
  "level": "failed",
  "method": "rules",
  "horizon_days": 7,
  "reasons": [
    "A última medição indica corte da fibra."
  ],
  "fiber_id": "F172",
  "as_of": "2026-01-17T03:00:00",
  "fail_loss_db": 3.0,
  "metrics": {
    "current_event_loss_db": 0.228,
    "slope_db_per_day": 0.9959,
    "days_to_threshold": 2.8
  }
}
```

### OpenAPI: rotas, parâmetros e schemas

Obtido de `/openapi.json`. Schemas de resposta referenciam os componentes OpenAPI retornados pelo servidor.

| Método e rota | Parâmetros | Resposta 200 |
|---|---|---|
| `GET /health` | Nenhum | OpenAPI sem schema (`{}`); corpo HTTP observado: `{"status":"ok"}` |
| `GET /meta` | Nenhum | `#/components/schemas/MetaResponse` |
| `GET /fibers` | `q` string opcional; `level` ∈ low/medium/high/failed opcional; `event_type` ∈ normal/fiber_tapping/bad_splice/bending_event/dirty_connector/fiber_cut opcional; `sort` ∈ risk/delta_loss/fiber_id/last_seen, default risk; `limit` inteiro 1–500, default 50; `offset` inteiro ≥0, default 0 | `FiberList` |
| `GET /fibers/{fiber_id}` | `fiber_id` string obrigatório no path | `FiberSummary` |
| `GET /fibers/{fiber_id}/measurements` | `fiber_id` string obrigatório; `start` e `end` datas opcionais; `limit` inteiro 1–5000, default 1000 | `MeasurementsResponse` |
| `GET /fibers/{fiber_id}/risk` | `fiber_id` string obrigatório no path | `RiskDetail` |
| `GET /alerts` | `days` inteiro 1–365 opcional; `severity` ∈ critical/high/medium opcional | `AlertList` |

Rotas tipadas retornam também `422` com `HTTPValidationError` para parâmetros inválidos. `/health` não declara response model tipado. Não há rotas POST/PUT/DELETE no OpenAPI observado.

### CORS

Configuração observada em `config.py`: `cors_origins="http://localhost:3000,http://127.0.0.1:3000"`; `cors_origin_regex=None`; middleware permite qualquer método e cabeçalho, mas as origens ficam limitadas à lista/regex. Preflight de `Origin: http://localhost:3000`, método GET: HTTP 200 e cabeçalho permitido.

Cabeçalhos completos da resposta preflight observada:

```json
{
  "date": "Mon, 26 Oct 2026 21:36:51 GMT",
  "server": "uvicorn",
  "vary": "Origin, Access-Control-Request-Method, Access-Control-Request-Headers, Access-Control-Request-Private-Network",
  "access-control-allow-methods": "DELETE, GET, HEAD, OPTIONS, PATCH, POST, PUT, QUERY",
  "access-control-max-age": "600",
  "access-control-allow-origin": "http://localhost:3000",
  "content-length": "2",
  "content-type": "text/plain; charset=utf-8"
}
```

## Passo 5 — Testes

Comando de suíte completa: `PYTHONDONTWRITEBYTECODE=1 ../.venv/bin/python -m pytest -v -p no:cacheprovider`, em `backend/`. Resultado: 38 passed, 0 failed, 0 skipped. Aviso: `StarletteDeprecationWarning` em `fastapi/testclient.py:1`: “Using `httpx` with `starlette.testclient` is deprecated; install `httpx2` instead.” O aviso ocorreu ao executar cada arquivo isoladamente também; não falhou testes.

### `backend/tests/test_api.py` — 5 testes aprovados

```text
PASSED test_health
PASSED test_meta_sintetico_mostra_aviso_e_dataset
PASSED test_meta_real_nao_tem_aviso
PASSED test_meta_sem_ficheiro_dá_dica
PASSED test_cors_permite_o_front_local
```

Não cobre: respostas HTTP reais via servidor Uvicorn separado, todos os endpoints, autenticação (inexistente), CORS para origem negada/regex e todos os cabeçalhos/métodos.

### `backend/tests/test_fibers.py` — 10 testes aprovados

```text
PASSED test_colunas_da_base_seguem_o_contrato_do_simulador
PASSED test_lista_todas_as_fibras_ordenadas_pela_maior_subida_de_perda
PASSED test_paginacao
PASSED test_filtros
PASSED test_detalhe_e_404
PASSED test_medicoes_em_ordem_cronologica_sem_campos_proibidos_nem_nan
PASSED test_limit_devolve_as_mais_recentes_e_intervalo_de_datas
PASSED test_meta_usa_a_base_e_o_json_do_simulador
PASSED test_base_e_reconstruida_quando_o_csv_e_regenerado
PASSED test_fonte_real_sem_dados_devolve_lista_vazia
```

Não cobre: concorrência durante reconstrução SQLite, CSV corrompido/tipos inválidos, limites máximos/zero para todos os query params, caminho com caracteres/links especiais, schema SQLite existente inválido, volume alto, base real válida ou `DATA_DIR` com estrutura de dados real.

### `backend/tests/test_risk.py` — 17 testes aprovados

```text
PASSED test_fibra_saudavel_com_ruido_e_baixa
PASSED test_evento_anomalo_mas_estavel_nao_e_risco
PASSED test_perda_a_subir_devagar_e_medio
PASSED test_perto_do_limite_e_a_subir_e_alto_com_dias_previstos
PASSED test_limite_atingido_ou_corte_e_falha
PASSED test_escuta_nao_e_degradacao_progressiva
PASSED test_degradacao_reparada_volta_a_baixo
PASSED test_escaloes_do_score_sao_coerentes
PASSED test_lista_vem_por_risco_e_com_contagens
PASSED test_filtro_por_nivel
PASSED test_fibras_que_falharam_na_janela_sao_marcadas_como_falhadas
PASSED test_nenhuma_fibra_saudavel_sai_como_alta_ou_falhada
PASSED test_risco_de_uma_fibra
PASSED test_alertas_ordenados_e_dentro_da_janela
PASSED test_falhas_recentes_geram_alerta_critico_e_antigas_nao
PASSED test_janela_e_severidade_nos_alertas
PASSED test_sem_dados_alertas_vazios
```

Não cobre: calibração probabilística, qualidade do risco em dados reais, limiar de tolerância em 2,90–3,00 dB, previsão de falha futura fora do horizonte/observação, edge cases com timestamps duplicados ou intervalos sem variância, combinação tapping com nível elevado, parâmetros negativos/zero injetados diretamente e `limit` em `/alerts` (não suportado).

### `backend/tests/test_simulator.py` — 6 testes aprovados

```text
PASSED test_colunas_do_contrato
PASSED test_reproduzivel_com_a_mesma_seed
PASSED test_nenhuma_medicao_depois_da_falha
PASSED test_rotulos_consistentes_com_o_horizonte
PASSED test_fibras_sem_falha_nunca_tem_rotulo_positivo
PASSED test_ha_positivos_e_negativos_e_valores_validos
```

Não cobre: exactidão do número `n_fibers_with_failure` versus falhas observadas; erro quando o pool público está vazio/colunas faltam; todos os parâmetros e combinações de cenários; duração da cauda e falha posterior a H; coerência física das medições; imagens/plot; robustez para configurações extremas ou weights inválidos.

## Passo 6 — Documentação

### Estrutura do README (resumo observado)

O README apresenta o sistema e aviso de dados sintéticos; pré-requisitos Python 3.10+/venv e espaço aproximado; preparo do venv na raiz para Linux/macOS e PowerShell; configuração opcional de `backend/.env`; criação SQLite sob demanda; testes, geração deliberada do dataset, comando Uvicorn e URLs; tabela de endpoints; estrutura e pendências. O README aponta a ingestão real e autenticação como ainda pendentes.

### Transcrição das seções de arranque do README

````markdown
## Pré-requisitos

- Python 3.10 ou superior (validado com Python 3.10.12), pip e suporte a `venv`.
- Cerca de 1 GB livre para as dependências de ML, incluindo XGBoost.
- Dependências oficiais e versões diretas testadas: `backend/requirements.txt`.

## Preparar o ambiente

Execute os comandos a partir da raiz. O ambiente virtual fica em `.venv/`.

### Linux e macOS

```bash
python3 --version
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r backend/requirements.txt
if [[ ! -f backend/.env ]]; then cp backend/.env.example backend/.env; fi
```

### Windows PowerShell

```powershell
py -3.10 --version
py -3.10 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r backend\requirements.txt
if (!(Test-Path backend\.env)) { Copy-Item backend\.env.example backend\.env }
```

Se a ativação no PowerShell for bloqueada, use `.venv\Scripts\python.exe` diretamente. As variáveis em `backend/.env` são opcionais; `DATA_SOURCE=synthetic` é o padrão. `DATA_SOURCE=real` apenas procura uma SQLite existente: a ingestão real ainda não está implementada. Não versionize o `.env` local.

## Dados e testes

O CSV sintético já está em `data/synthetic/`. A primeira rota que consulta dados cria `data/synthetic/otdr.sqlite` a partir do CSV; a base é reconstruída quando o CSV fica mais recente. Não é necessário regenerar o dataset.

Os comandos de teste e os módulos `app`/`ml` são executados a partir de `backend/`:

```bash
cd backend
python -m pip check
python -m pytest -q
```

Para gerar deliberadamente outro dataset (substitui os ficheiros sintéticos de destino), a partir de `backend/`:

```bash
python -m ml.simulator.generate --fibers 300 --horizon 14 --seed 7
```

## Iniciar a API

Com `.venv` ativo e a partir da raiz:

```bash
cd backend
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

API: <http://127.0.0.1:8000> · Health: <http://127.0.0.1:8000/health> · OpenAPI: <http://127.0.0.1:8000/docs> · Esquema: <http://127.0.0.1:8000/openapi.json>.

## Problemas frequentes

- **`No module named venv`:** em Debian/Ubuntu, instale `python3-venv` (ou o pacote da versão de Python escolhida) e crie novamente o ambiente.
- **`No module named app` ou `No module named ml`:** execute testes, simulador e Uvicorn a partir de `backend/`.
- **A API não encontra dados:** confirme `DATA_SOURCE=synthetic` e `data/synthetic/synthetic_measurements.csv`; consulte `GET /meta` para o diagnóstico.
- **A porta 8000 está ocupada:** use `--port 8001` e acesse o novo endereço.
- **O PowerShell bloqueia a ativação:** invoque `.venv\Scripts\python.exe` diretamente ou siga a política de desenvolvimento da organização.
````

### Transcrição da seção de endpoints do README

```markdown
| Rota | O que devolve |
|---|---|
| `GET /health` | API de pé |
| `GET /meta` | origem dos dados, se são simulados (banner), resumo do dataset |
| `GET /fibers` | lista com risco; filtros `q`, `level`, `event_type`; `sort`, `limit`, `offset`; `counts` por nível |
| `GET /fibers/{id}` | resumo de uma fibra |
| `GET /fibers/{id}/measurements` | histórico (`start`, `end`, `limit`) |
| `GET /fibers/{id}/risk` | nível, índice, motivos e métricas |
| `GET /alerts` | alertas activos (fibras medidas nos últimos `ALERT_WINDOW_DAYS` dias) |
```

### Transcrição integral: `docs/contrato-de-dados.md`

```markdown
# Contrato de dados — uma linha = uma medição OTDR de uma fibra num dia

Este é o formato ÚNICO que o resto do sistema (pré-processamento, modelos, API, painel) espera.
O simulador escreve neste formato; os dados reais terão de ser convertidos para ele
(em `backend/ml/sources/real.py`). Assim, trocar de simulado para real só mexe na fonte.

## Colunas (entram no sistema)

| Coluna | Tipo | Unidade | Descrição |
|---|---|---|---|
| `fiber_id` | texto | — | Código **anónimo e fixo** da fibra/ponto (ex.: F001). Nunca muda. |
| `timestamp` | texto ISO | — | Data e hora da medição (`2026-01-01T03:00:00`). |
| `fiber_length_km` | número | km | Comprimento do enlace (o OTDR dá-o pelo fim da fibra). |
| `wavelength_nm` | inteiro | nm | Comprimento de onda da medição. |
| `pulse_ns` | inteiro | ns | Largura do pulso. Mudanças aqui alteram o traço sem a fibra ter mudado. |
| `snr_db` | número | dB | Qualidade do sinal da medição. |
| `total_loss_db` | número | dB | Perda total do enlace. |
| `n_events` | inteiro | — | Nº de eventos detectados (conectores, emendas, anomalias). |
| `max_event_loss_db` | número | dB | Maior perda individual entre os eventos. |
| `max_reflectance_db` | número | dB | Reflectância do evento mais reflectivo (mais perto de 0 = mais reflexão). Vazio se não houve eventos. |
| `event_position_m` | número | m | Distância do evento dominante. |
| `event_type` | texto | — | `normal`, `fiber_tapping`, `bad_splice`, `bending_event`, `dirty_connector`, `fiber_cut`. |
| `failure_within_h` | 0/1 | — | **Alvo da previsão**: 1 se a fibra falha nos próximos H dias (H em `synthetic_meta.json`). |

## Colunas só de verificação (`gt_*`) — NUNCA usar como entrada do modelo

`gt_scenario`, `gt_days_to_failure`, `gt_is_failure_row`. Existem só porque no simulador sabemos a verdade.
Em dados reais não existem; usá-las no treino seria batota (fuga de informação).

## Regras de uso

1. **Dividir treino/teste por fibra e por data**, nunca por linha. Nenhuma fibra aparece nos dois lados.
2. **Remover as linhas com `gt_is_failure_row == 1`** do treino: a fibra já falhou, não há nada a prever.
   (Em dados reais, filtrar medições feitas depois do registo da avaria.)
3. Não usar acurácia como métrica: os positivos são raros (~1–2% das linhas). Usar recall, precisão,
   F1, AUC-PR e antecedência do alerta.
4. Comparar sempre com a referência simples de limiares fixos.

## Para converter dados reais

Cada medição real tem de ser reduzida a estas colunas. Se os dados vierem em ficheiros `.sor`,
os campos saem da tabela de eventos do ficheiro. Se faltar alguma coluna, dizer-me antes de adaptar.
O que não pode faltar: `fiber_id` anónimo e estável, `timestamp`, e o registo de avarias com datas.
```

### Transcrição integral: `docs/limitacoes.md`

```markdown
# Limitações do dataset sintético (devem constar na tese)

1. **Os dados são simulados.** Os resultados com eles provam que o método funciona num cenário controlado;
   NÃO representam o desempenho numa rede real.
2. **Os padrões de degradação são pressupostos** (ver `backend/ml/simulator/params.py`): perdas típicas de
   conectores/emendas, duração da degradação (20–90 dias), limiar de falha (3 dB num evento) e os 8 cenários
   com as suas proporções. A IA aprende essas regras. Devem ser revistas com a Eng. Alda e, quando possível,
   calibradas com medições reais.
3. **O dataset público (OTDR_data.csv) não permitiu derivar curvas de degradação**: dentro de cada classe,
   perda e reflectância são praticamente constantes (estados discretos, sem gravidade crescente). Por isso
   serve para o diagnóstico (classificar o evento), e não para calibrar a previsão.
4. **Falhas imprevisíveis incluídas de propósito** (cenário `sudden_cut`, 8% das fibras): cortes sem sinais
   prévios. Limitam o recall máximo possível, como na realidade.
5. **Casos difíceis incluídos de propósito**: eventos estáveis e degradações reparadas que NÃO falham,
   para medir falsos alarmes.
6. **Taxa de falhas alta para treino**: 35% das fibras falham na janela; numa rede real é muito menor.
7. **Efeitos simplificados**: ruído gaussiano, sazonalidade sinusoidal, 1 medição/dia, uma anomalia por fibra.
```

### Contradições entre documentação e código

1. `docs/contrato-de-dados.md` e o docstring de `app/config.py` dizem que trocar `DATA_SOURCE` basta para dados reais; `db.py` apenas procura `data/real/otdr.sqlite`, e não existe `routes/ingest.py` nem `ml/sources/real.py`. O próprio README atualizado reconhece que ingestão está pendente.
2. `docs/limitacoes.md` diz que 35% das fibras “falham na janela”. O metadata contabiliza 70/200=35% de fibras com falha planeada até ao fim da cauda; só 56/200=28% têm linha de falha no intervalo de observação de 180 dias.
3. A API `/meta` copia `n_fibers_with_failure=70` do metadata, sem distinguir as 56 observadas das 14 planejadas na cauda.
4. `RiskInfo` descreve `failed` como “a fibra já falhou”, mas `baseline.py` usa tolerância de 0,10 dB. F057, com 2,96 dB, é `failed` e a mensagem afirma que atingiu 3,0 dB, apesar de a leitura não chegar ao limite literal.
5. `README.md` documenta endpoints existentes, mas não um query `limit` para `/alerts`; a consulta `?limit=3` é ignorada, não limita resposta.
6. `main.py` descreve “diagnóstico de eventos e previsão de falhas”; o projeto atual não tem treino nem previsão ML, apenas risco baseado em regras.
7. `plot_examples.py` fixa a legenda em H=7 e baseline em 10 linhas, embora o gerador permita outro horizonte e o serviço use `baseline_window` configurável.
8. README anuncia pins diretos em requirements; dependências transitivas não estão lockadas, portanto resolução futura não é byte-a-byte reproduzível. Não foi testada compatibilidade Windows.

## Passo 7 — Prontidão para IA

### a) Bibliotecas observadas no venv

| Distribuição / módulo | Versão ou presença |
|---|---|
| NumPy | 2.2.6 |
| pandas | 2.3.3 |
| scikit-learn (`sklearn`) | 1.7.2, instalado |
| XGBoost | 3.2.0 |
| joblib | 1.6.0 |
| PyTorch (`torch`) | NÃO INSTALADO (`find_spec` false) |
| TensorFlow (`tensorflow`) | NÃO INSTALADO (`find_spec` false) |

`scikit-learn` é o nome da distribuição; `sklearn` é o nome do módulo importável. Não há evidência de PyTorch/TensorFlow no venv verificado.

### b) Modelo e treino

Não há modelo treinado encontrado nos formatos `.joblib`, `.pkl`, `.pt`, `.h5` ou JSON de XGBoost. Não existe script de treino (`train_test_split`, `fit`, XGB/RandomForest de treino) nos módulos Python atuais. `backend/ml/models/baseline.py` implementa apenas uma referência por regras. `backend/ml/simulator/windows.py` é utilitário opcional para anexar janelas do dataset público, não é código de treino.

### c) Colunas para modelo e leakage

Contrato: `fiber_id`, `timestamp`, `fiber_length_km`, `wavelength_nm`, `pulse_ns`, `snr_db`, `total_loss_db`, `n_events`, `max_event_loss_db`, `max_reflectance_db`, `event_position_m`, `event_type`, `failure_within_h`.

- Entrada candidata conforme contrato: medições físicas/características `fiber_length_km`, `wavelength_nm`, `pulse_ns`, `snr_db`, `total_loss_db`, `n_events`, `max_event_loss_db`, `max_reflectance_db`, `event_position_m`, `event_type`. `timestamp` pode gerar características temporais sem olhar o futuro; `fiber_id` serve para agrupar/separar, não deve ser feature que memorize a fibra.
- Proibidos como features: `failure_within_h` (alvo); `gt_scenario`, `gt_days_to_failure`, `gt_is_failure_row` (verdade sintética / leakage). Devem ser removidos também registros posteriores à avaria e a linha da falha, como o contrato especifica.
- Cuidado: `event_type=fiber_cut` identifica a falha já ocorrida; usar essa linha como entrada para prever a falha seria leakage operacional. O contrato orienta remover `gt_is_failure_row=1` no dataset sintético.
- `p1..p30` não fazem parte do contrato nem do SQLite; `windows.py` os anexa opcionalmente para diagnóstico, não para previsão segundo seu docstring.

### d) Baseline reutilizável

Sim. API individual: `assess_fiber(f: pd.DataFrame, horizon_days: int, fail_loss_db: float, p: RuleParams = RuleParams()) -> dict`; agregada: `assess_all(df: pd.DataFrame, horizon_days: int, fail_loss_db: float, p: RuleParams = RuleParams()) -> Dict[str, dict]`. É comparador de regras, não probabilidade calibrada.

### e) Rótulo de falha

No simulador, para cada medição com índice de dia `idx`, `dtf = failure_day - idx`; `failure_within_h = 1` quando `0 <= dtf <= H`, com H vindo de `Config.horizon_days` (default 7; override `--horizon`). A avaliação de H é inclusiva nas duas pontas. Sem failure_day, rótulo é zero. As linhas observadas param no dia da falha quando ela ocorre dentro de 180 dias. Falhas planejadas na cauda podem criar positivos nas últimas medições se estiverem até H dias adiante.

### f) Assunção/fixação de dias

- `params.py`: `n_days=180`, explicitamente 1 medição/dia; `horizon_days=7`; `missing_rate=0.03` dias; `tail_days=30`; `measure_hour=3`; degradação 20–90 dias; `snr_daily_std`.
- `generate.py`: converte índices em dias por `pd.to_timedelta(idx, unit="D")`; calcula `dtf` com diferença de índices; rótulo usa H dias; observação é `idx < n_days`.
- `degradation.py`: curvas indexadas por dia (`T`, onset/end, eventos e reparo por índice diário).
- `baseline.py`: converte timestamps em dias por `total_seconds()/86400`; janela de tendência 14 dias; estima `days_to_fail` em dB/dia.
- `config.py`: defaults H=7 e alertas 14 dias; H sintético pode vir do metadata.
- `alerts.py`: janela temporal usa `timedelta(days=window)`; default 14 dias, query days 1–365.
- `fibers.py`: `end` inclusivo implementado como `end + Timedelta(days=1)`.
- `plot_examples.py`: legenda fixa em 7 dias e baseline de 10 primeiras medições.
- `test_risk.py`: séries em `freq="D"`, H fixo 7; `test_fibers.py` e simulator test usam n_days como dias.
- O contrato define uma linha por fibra “num dia”; CSV tem lacunas aleatórias, não uma medição em absolutamente todos os dias.

## Passo 8 — Riscos e lacunas

Gravidade indicada em relação a uso/avaliação técnica; as linhas são as observadas no código.

1. **Média — contagem enganosa de falhas.** `backend/ml/simulator/generate.py:152` conta `gt_days_to_failure` não nulo, incluindo futuras falhas da cauda; `backend/ml/simulator/params.py:37` define cauda de 30 dias. Resultado: meta/API anunciam 70, embora só 56 tenham falha observada no horizonte de 180 dias. `backend/app/routes/meta.py:21-29` copia o número sem distinção.
2. **Média — rótulo/meta de limite de falha superestima “failed”.** `backend/ml/models/baseline.py:32,76` usa tolerância 0,10 dB, logo `last_loss >= 2.90` classifica como falha; `backend/app/schemas.py:65` define failed como fibra já falhada. A razão textual diz “atingiu 3,0 dB”. Caso concreto F057: 2,96 dB, risco failed, sem `gt_is_failure_row`; a classificação da regra é deliberada por tolerância, mas a mensagem é literalmente imprecisa.
3. **Baixa — query `limit` silenciosamente ignorada em alertas.** `backend/app/routes/alerts.py:44-51` só declara `days` e `severity`; `/alerts?limit=3` retornou todos os 15 itens sem 422 ou paginação.
4. **Baixa — gráfico não acompanha config.** `backend/ml/simulator/plot_examples.py:24,28` fixa baseline de 10 e H=7, podendo desenhar uma legenda incorreta após gerar dataset com outras configurações.
5. **Alta — API sem autenticação/autorização.** `backend/app/main.py:21-38` cria e registra a API sem middleware/dependência de autenticação; o próprio `README.md:102` assinala autenticação como necessária antes de expor dados reais. A API documentada liga em localhost, mas o middleware aceita métodos/headers todos e CORS não é controle de acesso.
6. **Média — documentação promete caminho de importação real inexistente.** `docs/contrato-de-dados.md:3-5` diz que trocar fonte basta e menciona `backend/ml/sources/real.py`; o arquivo/rota não existem. `backend/app/db.py:66-73` apenas procura uma eventual `data/real/otdr.sqlite`.
7. **Baixa — reprodutibilidade parcial de dependências.** `backend/requirements.txt:1-21` fixa versões diretas mas deixa transitivas livres; instalação futura pode resolver transitivas diferentes. O aviso Starlette/httpx foi observado nos testes e deve ser revisto quando as versões forem atualizadas.
8. **Baixa — consulta global de risco calcula `failed` mesmo depois de uma falha histórica.** `backend/app/routes/fibers.py:39-74` não filtra fibras que falharam; `backend/app/routes/alerts.py:51-59` filtra alertas por janela recente. `/fibers` e `/risk` continuam apresentando nível failed histórico; isso é diferente de “alerta ativo” e deve ficar claro para consumidores.
9. **Baixa — configurações sem uso atual.** `backend/app/config.py:85-91` define `Settings.real_dir` e `Settings.artifacts_dir`, sem uso nos fluxos encontrados; `backend/app/schemas.py:19` prepara `RiskMethod="ml_model"`, mas nunca é emitido.
10. **NÃO VERIFICADO — dados públicos/Windows/Git.** Distribuição do `OTDR_data.csv` e `.sor` não verificada pois ausentes; compatibilidade PowerShell não executada; sem `.git`, estado de alterações/versionamento não verificável.

### Fatos de prontidão resumidos

- API responde em HTTP; SQLite íntegra; suíte 38/38.
- Dados observados são 100% sintéticos; 200 fibras, 31.012 linhas, H=7.
- Não existe treino nem modelo ML treinado no repositório.
- scikit-learn/XGBoost estão instalados, mas isso não significa que haja modelo implementado.
- Não há ingestão de dados reais nem autenticação.
- Endpoint `/alerts` não aceita `limit`; `limit=3` foi ignorado durante a chamada real.
