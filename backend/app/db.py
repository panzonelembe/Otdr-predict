"""
Acesso aos dados (SQLite). Um ficheiro, zero configuração.

- Fonte "synthetic": a base data/synthetic/otdr.sqlite é construída a partir de
  synthetic_measurements.csv e reconstruída automaticamente se o CSV for regenerado.
- Fonte "real": data/real/otdr.sqlite será alimentada pelo importador (routes/ingest.py, por fazer).

A base guarda SÓ as colunas do contrato de dados (docs/contrato-de-dados.md).
As colunas `gt_*` (verdade do simulador) e as janelas p1..p30 ficam de fora de propósito.
"""
from __future__ import annotations

import os
import sqlite3
from contextlib import closing
from functools import lru_cache
from pathlib import Path
from typing import Optional, Tuple

import pandas as pd

from .config import Settings

# Espelha docs/contrato-de-dados.md (há um teste que garante que não se afasta do simulador).
MEASUREMENT_COLUMNS = [
    "fiber_id", "timestamp", "fiber_length_km", "wavelength_nm", "pulse_ns", "snr_db",
    "total_loss_db", "n_events", "max_event_loss_db", "max_reflectance_db",
    "event_position_m", "event_type", "failure_within_h",
]

_SCHEMA = """
CREATE TABLE measurements (
    fiber_id            TEXT    NOT NULL,
    timestamp           TEXT    NOT NULL,
    fiber_length_km     REAL,
    wavelength_nm       INTEGER,
    pulse_ns            INTEGER,
    snr_db              REAL,
    total_loss_db       REAL,
    n_events            INTEGER,
    max_event_loss_db   REAL,
    max_reflectance_db  REAL,
    event_position_m    REAL,
    event_type          TEXT,
    failure_within_h    INTEGER,
    PRIMARY KEY (fiber_id, timestamp)
);
"""


def _build_from_csv(csv: Path, db: Path) -> None:
    try:
        df = pd.read_csv(csv, usecols=MEASUREMENT_COLUMNS)[MEASUREMENT_COLUMNS]
    except ValueError as exc:
        raise ValueError(f"{csv.name} não cumpre o contrato de dados (colunas em falta): {exc}") from exc
    db.parent.mkdir(parents=True, exist_ok=True)
    tmp = db.with_name(db.name + ".tmp")
    tmp.unlink(missing_ok=True)
    with closing(sqlite3.connect(tmp)) as con:
        con.executescript(_SCHEMA)
        df.to_sql("measurements", con, if_exists="append", index=False)
        con.commit()
    os.replace(tmp, db)  # troca atómica: nunca se lê uma base a meio da escrita


def ensure_database(settings: Settings) -> Optional[Path]:
    """Devolve o caminho da base pronta a usar, ou None se ainda não há dados."""
    db = settings.db_path
    if settings.data_source == "synthetic":
        csv = settings.synthetic_csv
        if csv.exists() and (not db.exists() or db.stat().st_mtime < csv.stat().st_mtime):
            _build_from_csv(csv, db)
    return db if db.exists() else None


@lru_cache(maxsize=4)
def _load(db_path: str, mtime_ns: int, baseline_window: int) -> pd.DataFrame:
    """Lê tudo e acrescenta baseline e delta. Em cache; muda se o ficheiro mudar. NÃO modificar o resultado."""
    with closing(sqlite3.connect(db_path)) as con:
        df = pd.read_sql_query("SELECT * FROM measurements", con)
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    df = df.sort_values(["fiber_id", "timestamp"], kind="stable").reset_index(drop=True)
    baseline = df.groupby("fiber_id")["total_loss_db"].apply(lambda s: s.iloc[:baseline_window].median())
    df["baseline_loss_db"] = df["fiber_id"].map(baseline)
    df["delta_loss_db"] = df["total_loss_db"] - df["baseline_loss_db"]
    return df


def load_measurements(settings: Settings) -> Optional[pd.DataFrame]:
    db = ensure_database(settings)
    if db is None:
        return None
    return _load(str(db), db.stat().st_mtime_ns, settings.baseline_window)


def dataset_summary(settings: Settings) -> Optional[dict]:
    df = load_measurements(settings)
    if df is None:
        return None
    return {
        "n_fibers": int(df["fiber_id"].nunique()),
        "n_rows": int(len(df)),
        "start_date": df["timestamp"].min().date().isoformat(),
        "end_date": df["timestamp"].max().date().isoformat(),
    }


def fiber_summaries(settings: Settings) -> Optional[pd.DataFrame]:
    """Uma linha por fibra: a sua última medição + n_measurements, first/last_timestamp."""
    df = load_measurements(settings)
    if df is None:
        return None
    grouped = df.groupby("fiber_id", sort=True)
    out = grouped.tail(1).set_index("fiber_id")   # df está ordenado por fibra e data
    out["n_measurements"] = grouped.size()
    out["first_timestamp"] = grouped["timestamp"].min()
    out["last_timestamp"] = out["timestamp"]
    return out.reset_index()


def fiber_measurements(
    settings: Settings,
    fiber_id: str,
    start: Optional[pd.Timestamp] = None,
    end_exclusive: Optional[pd.Timestamp] = None,
    limit: Optional[int] = None,
) -> Optional[Tuple[float, int, pd.DataFrame]]:
    """(baseline, total no intervalo, medições). None se a fibra não existe."""
    df = load_measurements(settings)
    if df is None:
        return None
    f = df[df["fiber_id"] == fiber_id]
    if f.empty:
        return None
    baseline = float(f["baseline_loss_db"].iloc[0])
    if start is not None:
        f = f[f["timestamp"] >= start]
    if end_exclusive is not None:
        f = f[f["timestamp"] < end_exclusive]
    total = len(f)
    if limit is not None:
        f = f.tail(limit)   # gráficos querem o mais recente
    return baseline, total, f


def to_records(df: pd.DataFrame) -> list:
    """DataFrame -> lista de dicts com tipos Python nativos e NaN -> None (JSON válido)."""
    d = df.astype(object)
    return d.where(df.notna(), None).to_dict("records")
