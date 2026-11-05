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
        if last_type == "fiber_cut":
            reasons.append("A última medição indica corte da fibra.")
        elif last_loss >= fail_loss_db:
            reasons.append(f"A perda do evento ({_n(last_loss)} dB) atingiu o limite de falha ({_n(fail_loss_db, 1)} dB).")
        else:
            reasons.append(f"A perda do evento ({_n(last_loss)} dB) está dentro da tolerância de medição "
                           f"({_n(p.failure_tolerance_db)} dB) do limite de falha ({_n(fail_loss_db, 1)} dB).")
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
