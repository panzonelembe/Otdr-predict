"""
Gerador do dataset sintético de medições OTDR ao longo do tempo.

Uso (a partir da pasta backend/):
    python -m ml.simulator.generate
    python -m ml.simulator.generate --fibers 300 --days 240 --horizon 14 --seed 7
    python -m ml.simulator.generate --kaggle-csv ../data/raw/OTDR_data.csv   # anexa janelas P1..P30

Saídas (por defeito em ../data/synthetic/):
    synthetic_measurements.csv   -> contrato de dados (ver docs/contrato-de-dados.md)
    synthetic_meta.json          -> parâmetros, contagens e aviso (data_source = "synthetic")
"""
from __future__ import annotations

import argparse
import json
from dataclasses import asdict, replace
from pathlib import Path

import numpy as np
import pandas as pd

from .params import Config
from .scenarios import FiberPlan, plan_fiber

CONTRACT_COLUMNS = [
    "fiber_id", "timestamp", "fiber_length_km", "wavelength_nm", "pulse_ns", "snr_db",
    "total_loss_db", "n_events", "max_event_loss_db", "max_reflectance_db",
    "event_position_m", "event_type", "failure_within_h",
]
GT_COLUMNS = ["gt_scenario", "gt_days_to_failure", "gt_is_failure_row"]  # NÃO usar como features


def simulate_fiber(plan: FiberPlan, cfg: Config, rng) -> pd.DataFrame:
    n_days, H = cfg.n_days, cfg.horizon_days
    tf = plan.failure_day
    in_window_failure = tf is not None and tf < n_days
    last = tf if in_window_failure else n_days - 1

    present = rng.random(last + 1) >= cfg.missing_rate
    if in_window_failure:
        present[tf] = True                       # o dia da falha é sempre registado
    idx = np.flatnonzero(present)
    n = idx.size

    snr = np.clip(plan.snr_base + cfg.snr_daily_std * rng.standard_normal(n), 0.0, 40.0)
    sigma = cfg.loss_noise_k * 10 ** (-snr / 20.0)
    changed = rng.random(n) < cfg.pulse_change_prob
    pulse = np.where(changed, rng.choice(cfg.pulse_widths_ns, size=n), plan.pulse_ns)
    bias = np.where(pulse != plan.pulse_ns, rng.normal(0.0, cfg.pulse_bias_std_db, n), 0.0)
    seasonal = plan.seasonal_amp * np.sin(2 * np.pi * (idx + plan.seasonal_phase) / 365.0)

    st_loss = np.array([e.loss_db for e in plan.static])
    st_ref = np.array([e.reflect_db for e in plan.static])
    st_pos = np.array([e.position_m for e in plan.static])
    base_total = plan.atten_db_km * plan.length_km + st_loss.sum()
    total = base_total + seasonal + bias + sigma * rng.standard_normal(n)

    L = [np.tile(st_loss, (n, 1))]
    R = [np.tile(st_ref, (n, 1))]
    P = [np.tile(st_pos, (n, 1))]
    an_loss = np.zeros(n)
    if plan.anomaly is not None:
        an = plan.anomaly
        an_loss = an.curve[idx]
        sev = np.clip(an_loss / cfg.fail_loss_db, 0.0, 1.0)
        L.append(an_loss[:, None])
        R.append((an.reflect_start + (an.reflect_end - an.reflect_start) * sev)[:, None])
        P.append(np.full((n, 1), an.position_m))
        total = total + an_loss
    L, R, P = np.hstack(L), np.hstack(R), np.hstack(P)

    meas_loss = L + (0.02 + sigma / 2)[:, None] * rng.standard_normal(L.shape)
    detected = meas_loss >= cfg.detection_loss_db
    n_events = detected.sum(axis=1)
    max_loss = np.where(detected, meas_loss, 0.0).max(axis=1)
    max_ref = np.where(detected, R + 0.5 * rng.standard_normal(R.shape), -np.inf).max(axis=1)
    max_ref = np.where(np.isfinite(max_ref), max_ref, np.nan)   # sem eventos detectados -> vazio

    anomalous = an_loss >= cfg.anomaly_loss_db
    atype = plan.anomaly.type if plan.anomaly is not None else "normal"
    event_type = np.where(anomalous, atype, "normal").astype(object)
    dom = L.argmax(axis=1)
    position = P[np.arange(n), dom] + cfg.position_noise_m * rng.standard_normal(n)

    if plan.failure_mode == "cut" and in_window_failure:   # última linha = dia do corte
        j = n - 1
        total[j] = base_total + cfg.cut_loss_db
        n_events[j] = int((detected[j] & (P[j] <= plan.cut_position_m)).sum()) + 1
        max_loss[j] = cfg.cut_loss_db
        max_ref[j] = cfg.cut_reflect_db + 0.5 * rng.standard_normal()
        event_type[j] = "fiber_cut"
        position[j] = plan.cut_position_m + cfg.position_noise_m * rng.standard_normal()

    if tf is not None:
        dtf = (tf - idx).astype(float)
        label = ((dtf >= 0) & (dtf <= H)).astype(int)
    else:
        dtf = np.full(n, np.nan)
        label = np.zeros(n, dtype=int)

    ts = (pd.Timestamp(cfg.start_date) + pd.to_timedelta(idx, unit="D")
          + pd.Timedelta(hours=cfg.measure_hour))
    return pd.DataFrame({
        "fiber_id": plan.fiber_id,
        "timestamp": ts.strftime("%Y-%m-%dT%H:%M:%S"),
        "fiber_length_km": round(plan.length_km, 2),
        "wavelength_nm": cfg.wavelength_nm,
        "pulse_ns": pulse.astype(int),
        "snr_db": snr.round(1),
        "total_loss_db": total.round(3),
        "n_events": n_events.astype(int),
        "max_event_loss_db": max_loss.round(3),
        "max_reflectance_db": max_ref.round(1),
        "event_position_m": position.round(1),
        "event_type": event_type,
        "failure_within_h": label,
        "gt_scenario": plan.scenario,
        "gt_days_to_failure": dtf,
        "gt_is_failure_row": (idx == tf).astype(int) if in_window_failure else 0,
    })


def _scenario_list(cfg: Config, rng) -> list:
    """Contagens exactas por cenário (maior resto) e ordem embaralhada."""
    names = list(cfg.weights)
    raw = np.array([cfg.weights[k] for k in names]) / sum(cfg.weights.values()) * cfg.n_fibers
    counts = np.floor(raw).astype(int)
    for i in np.argsort(-(raw - counts))[: cfg.n_fibers - counts.sum()]:
        counts[i] += 1
    out = [nm for nm, c in zip(names, counts) for _ in range(c)]
    rng.shuffle(out)
    return out


def generate_dataset(cfg: Config, kaggle_csv: str | None = None):
    rng = np.random.default_rng(cfg.seed)
    scenarios = _scenario_list(cfg, rng)
    frames = []
    for i, sc in enumerate(scenarios, start=1):
        plan = plan_fiber(f"F{i:03d}", sc, cfg, rng)
        frames.append(simulate_fiber(plan, cfg, rng))
    df = pd.concat(frames, ignore_index=True)

    if kaggle_csv:
        from .windows import attach_windows
        df = attach_windows(df, kaggle_csv, rng)

    cols = CONTRACT_COLUMNS + GT_COLUMNS + [c for c in df.columns if c not in CONTRACT_COLUMNS + GT_COLUMNS]
    df = df[cols]

    fib = df.groupby("fiber_id")["gt_days_to_failure"].apply(lambda s: s.notna().any())
    meta = {
        "data_source": "synthetic",
        "warning": "Dados simulados: demonstram o método, não o desempenho em redes reais.",
        "n_fibers": int(df["fiber_id"].nunique()),
        "n_rows": int(len(df)),
        "n_fibers_with_failure": int(fib.sum()),
        "positive_rate": round(float(df["failure_within_h"].mean()), 4),
        "scenario_counts": df.groupby("gt_scenario")["fiber_id"].nunique().to_dict(),
        "config": asdict(cfg),
    }
    return df, meta


def main():
    ap = argparse.ArgumentParser(description="Gera o dataset sintético de medições OTDR.")
    ap.add_argument("--fibers", type=int)
    ap.add_argument("--days", type=int)
    ap.add_argument("--horizon", type=int)
    ap.add_argument("--seed", type=int)
    ap.add_argument("--out-dir", default=str(Path(__file__).resolve().parents[3] / "data" / "synthetic"))
    ap.add_argument("--kaggle-csv", default=None, help="OTDR_data.csv para anexar janelas p1..p30")
    a = ap.parse_args()

    over = {k: v for k, v in {"n_fibers": a.fibers, "n_days": a.days,
                              "horizon_days": a.horizon, "seed": a.seed}.items() if v is not None}
    cfg = replace(Config(), **over)
    df, meta = generate_dataset(cfg, a.kaggle_csv)

    out = Path(a.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    name = "synthetic_measurements_with_windows.csv" if a.kaggle_csv else "synthetic_measurements.csv"
    df.to_csv(out / name, index=False)
    (out / "synthetic_meta.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"{len(df)} linhas, {meta['n_fibers']} fibras, {meta['n_fibers_with_failure']} com falha, "
          f"taxa de positivos = {meta['positive_rate']:.2%}")
    print(f"Escrito em {out / name}")


if __name__ == "__main__":
    main()
