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
    n_fibers_failed_in_window: Optional[int] = None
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
