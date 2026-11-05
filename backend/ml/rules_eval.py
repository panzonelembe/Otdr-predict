"""Referência por regras (ml.models.baseline) avaliada medição a medição, só com o passado de cada fibra."""
from __future__ import annotations

import pandas as pd

from .models.baseline import assess_fiber

ALERT_LEVELS = ("high", "failed")


def rules_scores(df: pd.DataFrame, horizon_days: int, fail_loss_db: float) -> pd.DataFrame:
    """`df` ordenado por fibra e data. Devolve rules_score e rules_alert alinhados com `df`."""
    cols = ["fiber_id", "timestamp", "max_event_loss_db", "event_type"]
    score, alert = [], []
    for _, g in df[cols].groupby("fiber_id", sort=False):
        for i in range(len(g)):
            r = assess_fiber(g.iloc[: i + 1], horizon_days, fail_loss_db)
            score.append(r["risk_score"])
            alert.append(int(r["risk_level"] in ALERT_LEVELS))
    return pd.DataFrame({"rules_score": score, "rules_alert": alert}, index=df.index)
