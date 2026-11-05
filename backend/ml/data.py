"""
Carregamento dos dados e rotulagem (alvo `failure_within_h`).

Duas fontes, mesmo formato à saída (contrato de dados):
- load_synthetic(): lê o CSV simulado, tira as linhas de falha (gt_is_failure_row == 1) e as colunas gt_*.
- label_from_failures(): para DADOS REAIS. Recebe a tabela de medições e o registo de avarias
  {fiber_id: data_da_avaria} e calcula o alvo e remove medições feitas na/depois da avaria.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, Optional, Tuple

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SYNTHETIC_DIR = PROJECT_ROOT / "data" / "synthetic"
SYNTHETIC_CSV = SYNTHETIC_DIR / "synthetic_measurements.csv"
SYNTHETIC_META = SYNTHETIC_DIR / "synthetic_meta.json"
ARTIFACTS_DIR = Path(__file__).resolve().parent / "artifacts"

TARGET = "failure_within_h"
INPUT_COLUMNS = [
    "fiber_id", "timestamp", "fiber_length_km", "wavelength_nm", "pulse_ns", "snr_db",
    "total_loss_db", "n_events", "max_event_loss_db", "max_reflectance_db",
    "event_position_m", "event_type",
]


def sort_measurements(df: pd.DataFrame) -> pd.DataFrame:
    return df.sort_values(["fiber_id", "timestamp"], kind="stable").reset_index(drop=True)


def synthetic_horizon(default: int = 7) -> int:
    try:
        cfg = json.loads(SYNTHETIC_META.read_text(encoding="utf-8")).get("config", {})
        return int(cfg.get("horizon_days", default))
    except (OSError, ValueError):
        return default


def load_synthetic(path: Optional[Path] = None) -> Tuple[pd.DataFrame, Dict[str, pd.Timestamp]]:
    """Devolve (medições com alvo, {fibra: data da falha observada})."""
    raw = pd.read_csv(path or SYNTHETIC_CSV, parse_dates=["timestamp"])
    fail_rows = raw[raw["gt_is_failure_row"] == 1]
    failures = dict(zip(fail_rows["fiber_id"], fail_rows["timestamp"]))
    df = raw.loc[raw["gt_is_failure_row"] == 0, INPUT_COLUMNS + [TARGET]]
    return sort_measurements(df), failures


def label_from_failures(df: pd.DataFrame, failures: Dict[str, pd.Timestamp],
                        horizon_days: int) -> pd.DataFrame:
    """Dados reais: alvo = 1 se a fibra falha nos próximos `horizon_days` dias (inclusive)."""
    out = df.copy()
    out["timestamp"] = pd.to_datetime(out["timestamp"])
    fail_ts = pd.to_datetime(out["fiber_id"].map(failures))
    dtf = (fail_ts - out["timestamp"]).dt.total_seconds() / 86400.0
    out[TARGET] = ((dtf >= 0) & (dtf <= horizon_days)).astype(int)
    keep = fail_ts.isna() | (out["timestamp"] < fail_ts)
    return sort_measurements(out.loc[keep])
