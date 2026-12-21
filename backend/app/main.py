"""
API do OTDR Predict (FastAPI).

Correr (a partir de backend/):
    uvicorn app.main:app --reload --port 8000
Documentação interactiva: http://localhost:8000/docs

Rotas: /health, /meta, /fibers, /fibers/{id}, /fibers/{id}/measurements, /fibers/{id}/risk, /alerts.
Ainda por fazer: importação de medições (app/routes/ingest.py).
"""
from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import get_settings
from .routes import alerts, fibers, meta, risk

_settings = get_settings()

app = FastAPI(
    title=_settings.app_name,
    version=_settings.app_version,
    description="Diagnóstico de eventos e previsão de falhas em fibra óptica a partir de medições OTDR.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=_settings.cors_origin_list,
    allow_origin_regex=_settings.cors_origin_regex,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(meta.router)
app.include_router(fibers.router)
app.include_router(risk.router)
app.include_router(alerts.router)


@app.get("/health", tags=["sistema"])
def health():
    """Verificação rápida de que a API está de pé."""
    return {"status": "ok"}
