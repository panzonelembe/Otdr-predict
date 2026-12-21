"""
Cenários: decidem COMO cada fibra virtual se comporta ao longo do tempo.
Cada cenário devolve um FiberPlan (o "guião" da fibra); a medição em si
(ruído, SNR, etc.) é feita em generate.py.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional

import numpy as np

from . import degradation as dg
from .params import Config


@dataclass
class StaticEvent:
    position_m: float
    loss_db: float
    reflect_db: float
    kind: str  # "connector" | "splice"


@dataclass
class Anomaly:
    type: str              # uma das classes do dataset: bending_event, dirty_connector, ...
    position_m: float
    curve: np.ndarray      # perda verdadeira (dB) por dia
    reflect_start: float   # reflectância (dB) com severidade 0
    reflect_end: float     # reflectância (dB) com severidade máxima


@dataclass
class FiberPlan:
    fiber_id: str
    scenario: str
    length_km: float
    atten_db_km: float
    static: List[StaticEvent]
    snr_base: float
    pulse_ns: int
    seasonal_amp: float
    seasonal_phase: float
    anomaly: Optional[Anomaly] = None
    failure_day: Optional[int] = None
    failure_mode: Optional[str] = None      # "threshold" | "cut"
    cut_position_m: Optional[float] = None


def _static_events(cfg: Config, rng, length_m: float) -> List[StaticEvent]:
    events = []
    for _ in range(int(rng.integers(cfg.n_connectors[0], cfg.n_connectors[1] + 1))):
        events.append(StaticEvent(
            float(rng.uniform(0.02, 1.0) * length_m),
            float(rng.uniform(*cfg.connector_loss_db)),
            float(rng.uniform(*cfg.connector_reflect_db)),
            "connector"))
    for _ in range(int(rng.integers(cfg.n_splices[0], cfg.n_splices[1] + 1))):
        events.append(StaticEvent(
            float(rng.uniform(0.02, 1.0) * length_m),
            float(rng.uniform(*cfg.splice_loss_db)),
            cfg.splice_reflect_db,
            "splice"))
    return sorted(events, key=lambda e: e.position_m)


def plan_fiber(fiber_id: str, scenario: str, cfg: Config, rng) -> FiberPlan:
    T = cfg.n_days + cfg.tail_days
    length_km = float(rng.uniform(*cfg.length_km))
    length_m = length_km * 1000.0
    plan = FiberPlan(
        fiber_id=fiber_id, scenario=scenario, length_km=length_km,
        atten_db_km=float(rng.uniform(*cfg.atten_db_km)),
        static=_static_events(cfg, rng, length_m),
        snr_base=float(rng.uniform(*cfg.snr_base_db)),
        pulse_ns=int(rng.choice(cfg.pulse_widths_ns)),
        seasonal_amp=float(rng.uniform(*cfg.seasonal_amp_db)),
        seasonal_phase=float(rng.uniform(0, 365)),
    )
    pos = float(rng.uniform(0.05, 0.95) * length_m)
    fail = cfg.fail_loss_db
    conn_ref = float(rng.uniform(*cfg.connector_reflect_db))

    if scenario == "healthy":
        return plan

    if scenario == "stable_event":
        kind = str(rng.choice(["bending_event", "dirty_connector", "bad_splice"]))
        level = float(rng.uniform(0.35, 1.0))
        ref = {"bending_event": cfg.splice_reflect_db, "dirty_connector": -35.0, "bad_splice": -60.0}[kind]
        plan.anomaly = Anomaly(kind, pos, dg.constant(T, level, rng), ref, ref)
        return plan

    if scenario == "tapping":
        at = int(rng.integers(5, cfg.n_days))
        level = float(rng.uniform(0.4, 1.2))
        plan.anomaly = Anomaly("fiber_tapping", pos, dg.step_once(T, at, level, rng),
                               cfg.splice_reflect_db, cfg.splice_reflect_db)
        return plan

    if scenario == "degrade_repaired":
        kind = str(rng.choice(["bending_event", "dirty_connector"]))
        D = int(rng.integers(20, 61))
        onset = int(rng.integers(0, max(cfg.n_days - D - 10, 1)))
        end = onset + D
        peak = float(rng.uniform(0.35, 0.75)) * fail
        if kind == "bending_event":
            curve = dg.gradual(T, onset, end, peak, rng)
            r0 = r1 = cfg.splice_reflect_db
        else:
            curve = dg.intermittent(T, onset, end, peak, rng)
            r0, r1 = conn_ref, cfg.dirty_reflect_end_db
        curve = np.minimum(curve, 0.95 * fail)          # garante que nunca falha
        curve = dg.repair(curve, end + int(rng.integers(0, 10)))
        plan.anomaly = Anomaly(kind, pos, curve, r0, r1)
        return plan

    if scenario in ("bend_to_failure", "dirty_connector_to_failure", "bad_splice_to_failure"):
        D = int(rng.integers(cfg.degrade_days[0], cfg.degrade_days[1] + 1))
        end = int(rng.integers(D, T))                    # falha planeada; onset = end - D >= 0
        onset = end - D
        peak = 1.05 * fail
        if scenario == "bend_to_failure":
            kind, curve = "bending_event", dg.gradual(T, onset, end, peak, rng)
            r0 = r1 = cfg.splice_reflect_db
        elif scenario == "dirty_connector_to_failure":
            kind, curve = "dirty_connector", dg.intermittent(T, onset, end, peak, rng)
            r0, r1 = conn_ref, cfg.dirty_reflect_end_db
        else:
            kind, curve = "bad_splice", dg.stepwise(T, onset, end, peak, rng)
            r0 = r1 = -60.0
        crossed = np.flatnonzero(curve >= fail)
        plan.failure_day = int(crossed[0]) if crossed.size else end
        plan.failure_mode = "threshold"
        plan.anomaly = Anomaly(kind, pos, curve, r0, r1)
        return plan

    if scenario == "sudden_cut":
        plan.failure_day = int(rng.integers(10, T))
        plan.failure_mode = "cut"
        plan.cut_position_m = float(rng.uniform(0.1, 1.0) * length_m)
        return plan

    raise ValueError(f"Cenário desconhecido: {scenario}")
