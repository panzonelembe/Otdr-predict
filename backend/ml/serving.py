"""
Liga o modelo treinado à API. Um único ponto de entrada: `maybe_apply_model(settings, df, by_fiber)`.

- Recebe o resultado das regras (`assess_all`) e, se RISK_METHOD=ml_model e o modelo existir, devolve o mesmo
  dicionário com score (probabilidade calibrada), nível, `method="ml_model"` e motivos actualizados.
- Fibras já em "failed" (corte ou perda >= limite) mantêm sempre o resultado das regras: é um facto medido.
- Qualquer problema (modelo em falta, horizonte diferente, erro) faz voltar às regras, sem rebentar a API.
- O formato do dicionário não muda (mesmas chaves que `assess_fiber`).
"""
from __future__ import annotations

import logging
from functools import lru_cache
from pathlib import Path
from typing import Dict, Optional

import joblib
import numpy as np
import pandas as pd

from .data import ARTIFACTS_DIR, INPUT_COLUMNS, sort_measurements
from .features import build_features

log = logging.getLogger(__name__)
METHOD = "ml_model"


@lru_cache(maxsize=4)
def _load(path: str, mtime_ns: int) -> dict:
    return joblib.load(path)


def load_bundle(artifacts_dir: Path, name: str) -> Optional[dict]:
    p = Path(artifacts_dir) / f"model_{name}.joblib"
    if not p.exists():
        return None
    return _load(str(p), p.stat().st_mtime_ns)


def score_last(df: pd.DataFrame, bundle: dict) -> Dict[str, float]:
    """Probabilidade calibrada de falha nos próximos H dias, na ÚLTIMA medição de cada fibra."""
    d = sort_measurements(df[INPUT_COLUMNS])
    feats = build_features(d, bundle["feature_config"])
    last = feats.groupby("fiber_id", sort=False).tail(1)
    raw = bundle["model"].predict_proba(last[bundle["features"]].to_numpy())[:, 1]
    p = np.clip(bundle["calibrator"].predict(raw), 0.0, 1.0)
    return dict(zip(last["fiber_id"], p))


def _pct(p: float) -> str:
    return f"{p * 100:.0f}%"


def apply_model(df: pd.DataFrame, rules_by_fiber: Dict[str, dict], bundle: dict) -> Dict[str, dict]:
    probs = score_last(df, bundle)
    H = bundle["horizon_days"]
    hi, med = bundle["threshold_high"], bundle["threshold_medium"]
    out: Dict[str, dict] = {}
    for fid, r in rules_by_fiber.items():
        if r["risk_level"] == "failed" or fid not in probs:
            out[fid] = r
            continue
        p = float(probs[fid])
        level = "high" if p >= hi else "medium" if p >= med else "low"
        reasons = [f"O modelo de IA estima {_pct(p)} de probabilidade de falha nos próximos {H} dias."]
        if r["risk_level"] in ("high", "medium"):
            reasons += list(r["reasons"])
        elif level in ("high", "medium"):
            reasons.append("Os limiares fixos ainda não indicam risco; o modelo identificou um padrão "
                           "de degradação nas últimas medições.")
        out[fid] = {**r, "risk_score": round(p, 3), "risk_level": level, "method": METHOD, "reasons": reasons}
    return out


def maybe_apply_model(settings, df: pd.DataFrame, by_fiber: Dict[str, dict]) -> Dict[str, dict]:
    """Aplica o modelo se configurado; caso contrário (ou em caso de problema) devolve as regras."""
    if getattr(settings, "risk_method", "rules") != METHOD:
        return by_fiber
    try:
        bundle = load_bundle(getattr(settings, "artifacts_dir", ARTIFACTS_DIR),
                             getattr(settings, "model_name", "xgboost"))
        if bundle is None:
            log.warning("RISK_METHOD=ml_model mas não há modelo treinado; a usar regras.")
            return by_fiber
        h_cfg = getattr(settings, "horizon_days", bundle["horizon_days"])
        if int(h_cfg) != int(bundle["horizon_days"]):
            log.warning("Horizonte do modelo (%s) difere do dos dados (%s); a usar regras.",
                        bundle["horizon_days"], h_cfg)
            return by_fiber
        return apply_model(df, by_fiber, bundle)
    except Exception:  # a API nunca deve falhar por causa do modelo
        log.exception("Falha ao aplicar o modelo; a usar regras.")
        return by_fiber
