"""Divisão treino/teste por FIBRA (e opcionalmente por DATA). Nunca por linha."""
from __future__ import annotations

from typing import Dict, Tuple

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

from .data import TARGET


def split_masks(meta: pd.DataFrame, mode: str = "fiber", test_frac: float = 0.3, seed: int = 0,
                horizon_days: int = 7, cutoff_quantile: float = 0.6) -> Tuple[np.ndarray, np.ndarray, Dict]:
    """
    meta: colunas fiber_id, timestamp, failure_within_h.
    mode="fiber":      fibras de teste nunca aparecem no treino.
    mode="fiber_time": além disso, treino só com datas <= corte - H (embargo: os rótulos de treino
                       olham H dias para a frente) e teste só com datas >= corte.
    """
    fib = meta.groupby("fiber_id")[TARGET].max()
    stratify = fib.to_numpy() if (fib.sum() >= 2 and (len(fib) - fib.sum()) >= 2) else None
    train_f, test_f = train_test_split(fib.index.to_numpy(), test_size=test_frac,
                                       stratify=stratify, random_state=seed)
    train_f, test_f = set(train_f), set(test_f)
    assert not (train_f & test_f)
    tr = meta["fiber_id"].isin(train_f).to_numpy().copy()
    te = meta["fiber_id"].isin(test_f).to_numpy().copy()
    info = {"n_train_fibers": len(train_f), "n_test_fibers": len(test_f)}
    if mode == "fiber_time":
        ts = meta["timestamp"]
        cutoff = ts.sort_values().iloc[int(len(ts) * cutoff_quantile)]
        tr &= (ts <= cutoff - pd.Timedelta(days=horizon_days)).to_numpy()
        te &= (ts >= cutoff).to_numpy()
        info["cutoff"] = str(cutoff)
    elif mode != "fiber":
        raise ValueError(f"mode desconhecido: {mode}")
    return tr, te, info
