"""Métricas: por medição (precisão, recall, F1, AUC-PR), por alerta (falsos alarmes, antecedência) e calibração."""
from __future__ import annotations

from typing import Dict

import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score, f1_score, precision_recall_curve, precision_score, recall_score

from .data import TARGET


def best_f1_threshold(y: np.ndarray, score: np.ndarray) -> float:
    if y.sum() == 0:
        return 0.5
    p, r, thr = precision_recall_curve(y, score)
    f1 = 2 * p[:-1] * r[:-1] / (p[:-1] + r[:-1] + 1e-12)
    return float(thr[int(np.argmax(f1))])


def threshold_for_fa_rate(score: np.ndarray, neg_mask: np.ndarray, target_rate: float) -> float:
    """
    Limiar tal que a taxa de alertas (score > limiar) nas linhas de fibras SEM falha (`neg_mask`)
    seja <= `target_rate`. Usado para pôr a IA ao mesmo nível de falsos alarmes das regras.
    Deve ser calculado só com dados de TREINO.
    """
    neg = np.sort(np.asarray(score)[np.asarray(neg_mask)])
    if len(neg) == 0:
        return 0.5
    if target_rate <= 0:
        return float(neg[-1])
    k = min(max(int(np.floor(len(neg) * (1 - target_rate))), 0), len(neg) - 1)
    return float(neg[k])


def row_metrics(y: np.ndarray, score: np.ndarray, pred: np.ndarray) -> Dict[str, float]:
    return {
        "precision": precision_score(y, pred, zero_division=0),
        "recall": recall_score(y, pred, zero_division=0),
        "f1": f1_score(y, pred, zero_division=0),
        "auc_pr": average_precision_score(y, score) if y.sum() > 0 else np.nan,
    }


def ece(y: np.ndarray, p: np.ndarray, bins: int = 10) -> float:
    """Erro de calibração esperado (0 = probabilidades perfeitamente calibradas)."""
    idx = np.clip(np.digitize(p, np.linspace(0, 1, bins + 1)[1:-1]), 0, bins - 1)
    return float(sum((idx == b).mean() * abs(y[idx == b].mean() - p[idx == b].mean())
                     for b in range(bins) if (idx == b).any()))


def alert_metrics(meta: pd.DataFrame, pred: np.ndarray, failures: Dict[str, pd.Timestamp],
                  lookback_days: int = 30) -> Dict[str, float]:
    """
    Falsos alarmes: nas fibras SEM nenhum rótulo positivo, fracção de fibras que alguma vez dispararam
    e nº de alertas por 1000 medições.
    Antecedência: nas fibras que falharam, o 1.º alerta nos `lookback_days` antes da falha.
    Só conta falhas que têm medições nessa janela de observação.
    """
    m = meta.assign(pred=np.asarray(pred).astype(int))
    pos = m.groupby("fiber_id")[TARGET].max()
    neg = m[m["fiber_id"].isin(pos.index[pos == 0])]
    out = {
        "fa_fiber_rate": neg.groupby("fiber_id")["pred"].max().mean() if len(neg) else np.nan,
        "fa_per_1000_rows": 1000.0 * neg["pred"].sum() / len(neg) if len(neg) else np.nan,
    }
    by = {fid: g for fid, g in m.groupby("fiber_id")}
    leads, n_fail = [], 0
    for fid, ft in failures.items():
        g = by.get(fid)
        if g is None:
            continue
        w = g[(g["timestamp"] < ft) & (g["timestamp"] >= ft - pd.Timedelta(days=lookback_days))]
        if w.empty:
            continue
        n_fail += 1
        hit = w[w["pred"] == 1]
        if len(hit):
            leads.append((ft - hit["timestamp"].min()).total_seconds() / 86400.0)
    out.update({
        "n_failures": n_fail,
        "detect_rate": len(leads) / n_fail if n_fail else np.nan,
        "lead_median_days": float(np.median(leads)) if leads else np.nan,
    })
    return out
