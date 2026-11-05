"""
Curvas de degradação: perda (dB) de UM evento ao longo de T dias.
Cada função devolve um array de tamanho T (índice = dia).
"""
from __future__ import annotations

import numpy as np


def _ramp(T: int, onset: int, end: int, power: float) -> np.ndarray:
    t = np.arange(T)
    x = np.clip((t - onset) / max(end - onset, 1), 0.0, 1.0)
    return x ** power


def gradual(T, onset, end, peak, rng, power=None):
    """Curvatura: sobe devagar, muitas vezes acelerando perto do fim."""
    power = rng.uniform(1.0, 2.5) if power is None else power
    curve = peak * _ramp(T, onset, end, power)
    return np.clip(curve * (1.0 + 0.04 * rng.standard_normal(T)), 0.0, None)


def intermittent(T, onset, end, peak, rng):
    """Conector sujo: sobe com oscilações fortes (mexer no cabo muda a perda)."""
    curve = peak * _ramp(T, onset, end, rng.uniform(1.0, 2.0))
    return np.clip(curve * (1.0 + 0.15 * rng.standard_normal(T)), 0.0, None)


def stepwise(T, onset, end, peak, rng, n_steps=None):
    """Emenda má: piora por degraus; o último degrau chega ao pico em `end`."""
    n_steps = int(rng.integers(3, 7)) if n_steps is None else n_steps
    times = np.sort(rng.integers(onset, end + 1, size=n_steps))
    times[-1] = end
    levels = np.sort(rng.uniform(0.05, 1.0, size=n_steps))
    levels = levels / levels[-1]
    curve = np.zeros(T)
    for tt, lv in zip(times, levels):
        curve[tt:] = peak * lv
    return np.clip(curve * (1.0 + 0.02 * rng.standard_normal(T)), 0.0, None)


def constant(T, level, rng):
    """Evento estável desde o dia 0 (não piora)."""
    return np.clip(level * (1.0 + 0.02 * rng.standard_normal(T)), 0.0, None)


def step_once(T, at, level, rng):
    """Degrau único (ex.: escuta com acoplador) que depois fica estável."""
    curve = np.zeros(T)
    curve[at:] = level
    return np.clip(curve * (1.0 + 0.02 * rng.standard_normal(T)), 0.0, None)


def repair(curve, day):
    """Reparação: o evento desaparece a partir de `day`."""
    out = curve.copy()
    out[day:] = 0.0
    return out
