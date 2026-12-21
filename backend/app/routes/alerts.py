"""
GET /alerts — alertas activos: fibras medidas nos últimos N dias do dataset (N = ALERT_WINDOW_DAYS).

Um alerta por fibra, pela prioridade: falha > risco alto > escuta > risco médio.
O "agora" é a última medição do dataset, e não o relógio do servidor (assim a demonstração
com dados simulados funciona sempre).
"""
from __future__ import annotations

from datetime import timedelta
from typing import Optional

import pandas as pd
from fastapi import APIRouter, Depends, Query

from ..config import Settings, get_settings
from ..deps import Assessments, get_assessments
from ..schemas import AlertList, Severity

router = APIRouter(tags=["alertas"])

SEVERITY_ORDER = {"critical": 0, "high": 1, "medium": 2}


def _alert_for(r: dict, horizon: int, cutoff: pd.Timestamp):
    """(kind, severity, mensagem, timestamp) ou None."""
    fid, score = r["fiber_id"], r["risk_score"]
    if r["last_timestamp"] < cutoff:
        return None                                       # fibra sem medições recentes: histórico, não alerta
    if r["risk_level"] == "failed":
        return "failure", "critical", f"{fid}: {r['reasons'][0]}", r["last_timestamp"]
    if r["risk_level"] == "high":
        if r["method"] == "ml_model":
            return ("high_risk", "high",
                    f"{fid}: risco alto de falha nos próximos {horizon} dias (probabilidade {round(score * 100)}%).", r["last_timestamp"])
        return ("high_risk", "high",
                f"{fid}: risco alto de falha nos próximos {horizon} dias (índice {score:.2f}).", r["last_timestamp"])
    if r["last_event_type"] == "fiber_tapping" and r["event_since"] is not None and r["event_since"] >= cutoff:
        return ("tapping", "high",
                f"{fid}: possível escuta detectada na fibra (desde {r['event_since']:%d/%m/%Y}).", r["event_since"])
    if r["risk_level"] == "medium":
        if r["method"] == "ml_model":
            return ("medium_risk", "medium",
                f"{fid}: risco médio de falha nos próximos {horizon} dias (probabilidade {round(score * 100)}%).", r["last_timestamp"])
        return ("medium_risk", "medium",
                f"{fid}: risco médio, a perda está a subir (índice {score:.2f}).", r["last_timestamp"])
    return None


@router.get("/alerts", response_model=AlertList)
def list_alerts(
    days: Optional[int] = Query(None, ge=1, le=365, description="Janela em dias (por defeito, ALERT_WINDOW_DAYS)."),
    severity: Optional[Severity] = Query(None),
    limit: Optional[int] = Query(None, ge=1, le=500),
    settings: Settings = Depends(get_settings),
    a: Optional[Assessments] = Depends(get_assessments),
):
    window = days or settings.alert_window_days
    if a is None:
        return AlertList(as_of=pd.Timestamp.now().to_pydatetime(), window_days=window, total=0, items=[])
    cutoff = a.as_of - timedelta(days=window)
    items = []
    for r in a.by_fiber.values():
        found = _alert_for(r, a.horizon_days, cutoff)
        if found is None:
            continue
        kind, sev, msg, ts = found
        if severity and sev != severity:
            continue
        items.append({
            "id": f"{r['fiber_id']}:{kind}:{ts:%Y-%m-%d}", "fiber_id": r["fiber_id"], "kind": kind,
            "severity": sev, "message": msg, "timestamp": ts, "risk_score": r["risk_score"],
            "event_type": r["last_event_type"],
        })
    items.sort(key=lambda x: (SEVERITY_ORDER[x["severity"]], -x["risk_score"], x["fiber_id"]))
    total = len(items)
    if limit is not None:
        items = items[:limit]
    return AlertList(as_of=a.as_of, window_days=window, total=total, items=items)
