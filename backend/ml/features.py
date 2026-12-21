"""
Características (features) CAUSAIS: cada linha só usa medições dessa fibra até àquele instante.

Regras anti-fuga de informação:
- a perda de referência da fibra é a mediana das primeiras `ref_points` medições VISTAS ATÉ À LINHA
  (nas primeiras linhas é a mediana do que já existe), nunca das 10 primeiras de toda a história;
- janelas em tempo ("7D", "14D"), não em nº de linhas: funciona com medições não diárias;
- `fiber_id`, `timestamp`, `wavelength_nm` e tudo o que é gt_* NÃO são características.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import List, Tuple

import numpy as np
import pandas as pd

KEYS = ["fiber_id", "timestamp"]
TYPES = ["bad_splice", "bending_event", "dirty_connector", "fiber_tapping", "fiber_cut"]
REFL_FILL = -90.0   # abaixo do mínimo possível: "sem reflexão"


@dataclass(frozen=True)
class FeatureConfig:
    ref_points: int = 10               # medições usadas para a referência da fibra
    windows: Tuple[str, ...] = ("7D", "14D")   # janelas de tendência (strings de tempo do pandas)
    min_slope_points: int = 4          # mínimo de pontos na janela para calcular inclinação
    smooth_rows: int = 3               # mediana das últimas N medições (tira ruído)


def _slope(t: pd.Series, y: pd.Series, window: str, min_points: int) -> pd.Series:
    """Inclinação da regressão linear y~t numa janela de tempo (unidades de y por dia)."""
    n = y.rolling(window).count()
    sx, sy = t.rolling(window).sum(), y.rolling(window).sum()
    sxy, sxx = (t * y).rolling(window).sum(), (t * t).rolling(window).sum()
    den = n * sxx - sx ** 2
    slope = (n * sxy - sx * sy) / den
    return slope.where((n >= min_points) & (den > 1e-6))


def _ref(s: pd.Series, n_ref: int) -> pd.Series:
    """Referência causal: mediana das primeiras n_ref medições vistas até cada linha."""
    r = s.expanding().median()
    return r.where(np.arange(len(s)) < n_ref).ffill()


def _fiber_features(g: pd.DataFrame, cfg: FeatureConfig) -> pd.DataFrame:
    n = len(g)
    idx = pd.DatetimeIndex(g["timestamp"])
    t = pd.Series(np.asarray((idx - idx[0]).total_seconds(), dtype=float) / 86400.0, index=idx)

    def S(col: str) -> pd.Series:
        return pd.Series(g[col].to_numpy(dtype=float), index=idx)

    ev, tl, nev, snr = S("max_event_loss_db"), S("total_loss_db"), S("n_events"), S("snr_db")
    refl_raw = S("max_reflectance_db")
    refl = refl_raw.fillna(REFL_FILL)
    types = g["event_type"].to_numpy()
    pulse = g["pulse_ns"].to_numpy()

    f = {
        "ev_now": ev.to_numpy(),
        "ev_med": ev.rolling(cfg.smooth_rows, min_periods=1).median().to_numpy(),
        "ev_minus_ref": (ev - _ref(ev, cfg.ref_points)).to_numpy(),
        "ev_diff1": ev.diff().fillna(0).to_numpy(),
        "tl_minus_ref": (tl - _ref(tl, cfg.ref_points)).to_numpy(),
        "n_events_minus_ref": (nev - _ref(nev, cfg.ref_points)).to_numpy(),
        "refl_now": refl.to_numpy(),
        "refl_minus_ref": (refl - _ref(refl, cfg.ref_points)).to_numpy(),
        "refl_missing": refl_raw.isna().astype(float).to_numpy(),
        "snr_db": snr.to_numpy(),
        "pulse_ns": pulse.astype(float),
        "pulse_changed": np.r_[0.0, (pulse[1:] != pulse[:-1]).astype(float)],
        "pos_shift_m": S("event_position_m").diff().abs().fillna(0).to_numpy(),
        "gap_days": t.diff().fillna(0).to_numpy(),
        "n_obs": np.arange(n, dtype=float),
        "fiber_length_km": g["fiber_length_km"].to_numpy(dtype=float),
    }
    for w in cfg.windows:
        r = ev.rolling(w)
        f[f"ev_slope_{w}"] = _slope(t, ev, w, cfg.min_slope_points).to_numpy()
        f[f"ev_std_{w}"] = r.std().to_numpy()
        f[f"ev_range_{w}"] = (r.max() - r.min()).to_numpy()
        f[f"n_pts_{w}"] = r.count().to_numpy()
    wl = cfg.windows[-1]
    f[f"tl_slope_{wl}"] = _slope(t, tl, wl, cfg.min_slope_points).to_numpy()

    for ty in TYPES:
        f[f"type_{ty}"] = (types == ty).astype(float)
    days_in_event = np.zeros(n)
    run_start = 0.0
    tv = t.to_numpy()
    for i in range(n):
        if i == 0 or types[i] != types[i - 1]:
            run_start = tv[i]
        days_in_event[i] = 0.0 if types[i] == "normal" else tv[i] - run_start
    f["days_in_event"] = days_in_event

    out = pd.DataFrame(f)
    out.insert(0, "timestamp", g["timestamp"].to_numpy())
    out.insert(0, "fiber_id", g["fiber_id"].to_numpy())
    return out


def build_features(df: pd.DataFrame, cfg: FeatureConfig = FeatureConfig()) -> pd.DataFrame:
    """`df` ordenado por fibra e data (ver data.sort_measurements). A saída tem as mesmas linhas, na mesma ordem."""
    parts = [_fiber_features(g, cfg) for _, g in df.groupby("fiber_id", sort=False)]
    out = pd.concat(parts, ignore_index=True)
    assert len(out) == len(df) and (out["fiber_id"].to_numpy() == df["fiber_id"].to_numpy()).all()
    return out.fillna(0.0)


def feature_columns(feats: pd.DataFrame) -> List[str]:
    return [c for c in feats.columns if c not in KEYS]
