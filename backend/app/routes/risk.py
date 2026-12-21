"""GET /fibers/{id}/risk — risco de falha de uma fibra, com os motivos e as métricas."""
from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException

from ..deps import Assessments, get_assessments
from ..schemas import RiskDetail

router = APIRouter(tags=["risco"])


@router.get("/fibers/{fiber_id}/risk", response_model=RiskDetail)
def fiber_risk(fiber_id: str, a: Optional[Assessments] = Depends(get_assessments)):
    """
    Hoje usa a referência por regras (`method` = "rules"). Quando o modelo treinado estiver ligado,
    `method` passa a "ml_model" e o formato da resposta não muda.
    """
    r = a.by_fiber.get(fiber_id) if a is not None else None
    if r is None:
        raise HTTPException(status_code=404, detail=f"Fibra '{fiber_id}' não encontrada.")
    return RiskDetail(
        fiber_id=fiber_id, score=r["risk_score"], level=r["risk_level"], method=r["method"],
        horizon_days=a.horizon_days, reasons=r["reasons"], as_of=r["last_timestamp"],
        fail_loss_db=a.fail_loss_db, metrics=r["metrics"],
    )
