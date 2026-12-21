"""
(Opcional) Anexa a cada medição uma janela de 30 pontos (p1..p30) tirada do dataset
público (OTDR_data.csv) da MESMA classe que o event_type da medição.

Atenção: o dataset público tem estados discretos por classe (sem escala de gravidade),
por isso a escolha é aleatória dentro da classe. Serve para o módulo de DIAGNÓSTICO
(mostrar no painel a classe do evento actual), não para a previsão.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

CLASS_MAP = {
    "normal": 0, "fiber_tapping": 1, "bad_splice": 2,
    "bending_event": 3, "dirty_connector": 4, "fiber_cut": 5,
}


def attach_windows(df: pd.DataFrame, kaggle_csv: str, rng) -> pd.DataFrame:
    k = pd.read_csv(kaggle_csv, index_col=0).drop_duplicates()   # remove as duplicatas
    cols = [f"P{i}" for i in range(1, 31)]
    out = np.full((len(df), 30), np.nan)
    src = np.full(len(df), -1, dtype=int)
    for name, code in CLASS_MAP.items():
        mask = (df["event_type"] == name).to_numpy()
        if not mask.any():
            continue
        pool = k[k["Class"] == code]
        pick = rng.integers(0, len(pool), size=int(mask.sum()))
        out[mask] = pool[cols].to_numpy()[pick]
        src[mask] = pool.index.to_numpy()[pick]
    df = df.copy()
    for i, c in enumerate(cols):
        df[c.lower()] = out[:, i]
    df["kaggle_row"] = src
    return df
