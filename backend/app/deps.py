"""
Dependência partilhada pelas rotas: avaliação de risco de TODAS as fibras (em cache).

Hoje o risco vem da referência por regras (ml/models/baseline.py). Quando o modelo treinado
estiver ligado, muda só `_compute` (method passa a "ml_model") e as rotas não mudam.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Optional

import pandas as pd
from fastapi import Depends

from ml.models.baseline import assess_all

from .config import Settings, get_settings
from .db import ensure_database, load_measurements
from .schemas import RiskInfo

LEVELS = ("low", "medium", "high", "failed")


@dataclass
class Assessments:
    as_of: pd.Timestamp                 # última medição de todo o dataset
    horizon_days: int
    fail_loss_db: float
    by_fiber: Dict[str, dict]
    counts: Dict[str, int]


_cache: dict = {}   # só guarda a última avaliação; muda quando a base ou os parâmetros mudam


def _compute(settings: Settings, df: pd.DataFrame) -> Assessments:
    horizon = settings.horizon_days
    by_fiber = assess_all(df, horizon, settings.fail_loss_db)
    from ml.serving import maybe_apply_model
    by_fiber = maybe_apply_model(settings, df, by_fiber)
    counts = {lv: 0 for lv in LEVELS}
    for r in by_fiber.values():
        counts[r["risk_level"]] += 1
    return Assessments(as_of=df["timestamp"].max(), horizon_days=horizon,
                       fail_loss_db=settings.fail_loss_db, by_fiber=by_fiber, counts=counts)


def get_assessments(settings: Settings = Depends(get_settings)) -> Optional[Assessments]:
    db = ensure_database(settings)
    if db is None:
        return None
    key = (str(db), db.stat().st_mtime_ns, settings.baseline_window, settings.horizon_days, settings.fail_loss_db)
    if key not in _cache:
        df = load_measurements(settings)
        _cache.clear()
        _cache[key] = _compute(settings, df)
    return _cache[key]


def risk_info(a: Assessments, fiber_id: str) -> Optional[RiskInfo]:
    r = a.by_fiber.get(fiber_id)
    if r is None:
        return None
    return RiskInfo(score=r["risk_score"], level=r["risk_level"], method=r["method"],
                    horizon_days=a.horizon_days, reasons=r["reasons"])
