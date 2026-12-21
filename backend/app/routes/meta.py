"""GET /meta — de onde vêm os dados (e se o painel deve avisar que são simulados)."""
from __future__ import annotations

import json
from typing import Optional

from fastapi import APIRouter, Depends

from ..config import Settings, get_settings
from ..db import dataset_summary
from ..schemas import DatasetInfo, MetaResponse

router = APIRouter(tags=["sistema"])

SIMULATED_WARNING = (
    "Dados simulados – demonstração. Os resultados mostram que o método funciona, "
    "não o desempenho em redes reais."
)


def _simulator_extras(settings: Settings) -> dict:
    """Informação que só o simulador conhece (falhas, horizonte). Vazio para dados reais."""
    if not settings.is_simulated or not settings.synthetic_meta.exists():
        return {}
    meta = json.loads(settings.synthetic_meta.read_text(encoding="utf-8"))
    return {
        "n_fibers_with_failure": meta.get("n_fibers_with_failure"),
        "n_fibers_failed_in_window": meta.get("n_fibers_failed_in_window"),
        "positive_rate": meta.get("positive_rate"),
        "horizon_days": meta.get("config", {}).get("horizon_days"),
    }


@router.get("/meta", response_model=MetaResponse)
def meta(settings: Settings = Depends(get_settings)):
    """
    Quando `is_simulated` é true o painel mostra o banner; com DATA_SOURCE=real o aviso some sozinho.
    Os números do dataset vêm da própria base, por isso valem para dados simulados e reais.
    """
    summary = dataset_summary(settings)
    dataset: Optional[DatasetInfo] = (
        DatasetInfo(**summary, **_simulator_extras(settings)) if summary is not None else None
    )
    hint = None
    if dataset is None:
        hint = ("Dataset não encontrado. Gere-o com: python -m ml.simulator.generate"
                if settings.is_simulated else "Ainda não há dados reais importados.")
    return MetaResponse(
        app=settings.app_name,
        version=settings.app_version,
        data_source=settings.data_source,
        is_simulated=settings.is_simulated,
        warning=SIMULATED_WARNING if settings.is_simulated else None,
        data_available=dataset is not None,
        dataset=dataset,
        hint=hint,
    )
