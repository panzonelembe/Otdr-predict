"""
Fibras: lista, detalhe e histórico de medições.

O campo `risk` vem da avaliação de risco (hoje: regras; depois: modelo treinado).
Por defeito a lista vem com as fibras mais arriscadas primeiro (as que já falharam à cabeça).
"""
from __future__ import annotations

from datetime import date
from typing import Literal, Optional

import pandas as pd
from fastapi import APIRouter, Depends, HTTPException, Query

from ..config import Settings, get_settings
from ..db import fiber_measurements, fiber_summaries, to_records
from ..deps import Assessments, get_assessments, risk_info
from ..schemas import (EventType, FiberList, FiberSummary, Measurement, MeasurementsResponse,
                       RiskLevel)

router = APIRouter(prefix="/fibers", tags=["fibras"])

_MEASUREMENT_FIELDS = list(Measurement.model_fields)


def _to_summary(rec: dict, a: Optional[Assessments]) -> FiberSummary:
    return FiberSummary(
        fiber_id=rec["fiber_id"],
        fiber_length_km=rec["fiber_length_km"],
        n_measurements=rec["n_measurements"],
        first_timestamp=rec["first_timestamp"],
        last_timestamp=rec["last_timestamp"],
        baseline_loss_db=rec["baseline_loss_db"],
        last=Measurement(**{k: rec[k] for k in _MEASUREMENT_FIELDS}),
        risk=risk_info(a, rec["fiber_id"]) if a is not None else None,
    )


@router.get("", response_model=FiberList)
def list_fibers(
    q: Optional[str] = Query(None, description="Procura no código da fibra (ex.: F01)."),
    level: Optional[RiskLevel] = Query(None, description="Filtra pelo nível de risco."),
    event_type: Optional[EventType] = Query(None, description="Filtra pelo tipo de evento da última medição."),
    sort: Literal["risk", "delta_loss", "fiber_id", "last_seen"] = Query(
        "risk", description="risk = mais arriscadas primeiro; delta_loss = maior subida de perda primeiro."),
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0),
    settings: Settings = Depends(get_settings),
    a: Optional[Assessments] = Depends(get_assessments),
):
    df = fiber_summaries(settings)
    if df is None or a is None:
        return FiberList(total=0, counts={}, items=[])
    df = df.assign(
        risk_score=df["fiber_id"].map(lambda f: a.by_fiber[f]["risk_score"]),
        risk_level=df["fiber_id"].map(lambda f: a.by_fiber[f]["risk_level"]),
    )
    if q:
        df = df[df["fiber_id"].str.contains(q, case=False, regex=False)]
    if level:
        df = df[df["risk_level"] == level]
    if event_type:
        df = df[df["event_type"] == event_type]
    total = len(df)
    if sort == "risk":
        df = df.sort_values(["risk_score", "delta_loss_db", "fiber_id"], ascending=[False, False, True])
    elif sort == "delta_loss":
        df = df.sort_values(["delta_loss_db", "fiber_id"], ascending=[False, True])
    elif sort == "last_seen":
        df = df.sort_values(["last_timestamp", "fiber_id"], ascending=[False, True])
    else:
        df = df.sort_values("fiber_id")
    page = df.iloc[offset: offset + limit]
    return FiberList(total=total, counts=a.counts, items=[_to_summary(r, a) for r in to_records(page)])


@router.get("/{fiber_id}", response_model=FiberSummary)
def get_fiber(fiber_id: str, settings: Settings = Depends(get_settings),
              a: Optional[Assessments] = Depends(get_assessments)):
    df = fiber_summaries(settings)
    row = df[df["fiber_id"] == fiber_id] if df is not None else None
    if row is None or row.empty:
        raise HTTPException(status_code=404, detail=f"Fibra '{fiber_id}' não encontrada.")
    return _to_summary(to_records(row)[0], a)


@router.get("/{fiber_id}/measurements", response_model=MeasurementsResponse)
def get_measurements(
    fiber_id: str,
    start: Optional[date] = Query(None, description="Primeiro dia (inclusive)."),
    end: Optional[date] = Query(None, description="Último dia (inclusive)."),
    limit: int = Query(1000, ge=1, le=5000, description="Máximo de medições; vêm as mais recentes."),
    settings: Settings = Depends(get_settings),
):
    res = fiber_measurements(
        settings, fiber_id,
        start=pd.Timestamp(start) if start else None,
        end_exclusive=pd.Timestamp(end) + pd.Timedelta(days=1) if end else None,
        limit=limit,
    )
    if res is None:
        raise HTTPException(status_code=404, detail=f"Fibra '{fiber_id}' não encontrada.")
    baseline, total, df = res
    return MeasurementsResponse(
        fiber_id=fiber_id,
        baseline_loss_db=baseline,
        total=total,
        items=[Measurement(**r) for r in to_records(df[_MEASUREMENT_FIELDS])],
    )
