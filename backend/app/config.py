"""
Configuração da API.

Os valores vêm de variáveis de ambiente ou do ficheiro backend/.env (ver .env.example).
O mais importante: DATA_SOURCE decide se o sistema trabalha com dados simulados ou reais.
Trocar de "synthetic" para "real" é a única mudança de configuração necessária quando
os dados reais chegarem (o resto do sistema lê o mesmo contrato de dados).
"""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Literal, Optional

from pydantic_settings import BaseSettings, SettingsConfigDict

# backend/app/config.py -> parents[0]=app, [1]=backend, [2]=raiz do projecto
BACKEND_DIR = Path(__file__).resolve().parents[1]
PROJECT_ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=BACKEND_DIR / ".env", extra="ignore")

    app_name: str = "OTDR Predict API"
    app_version: str = "0.1.0"

    # "synthetic" = dados simulados | "real" = dados de laboratório/operadora
    data_source: Literal["synthetic", "real"] = "synthetic"
    risk_method: Literal["rules", "ml_model"] = "rules"
    model_name: str = "xgboost"

    # CORS: origens do front autorizadas (separadas por vírgulas)
    cors_origins: str = "http://localhost:3000,http://127.0.0.1:3000"
    cors_origin_regex: Optional[str] = None

    # Pasta de dados (None = <raiz>/data)
    data_dir: Optional[Path] = None

    # Nº de primeiras medições de cada fibra usadas para definir a sua perda de referência (baseline).
    # delta_loss_db = perda actual - baseline.
    baseline_window: int = 10

    # Risco e alertas
    fail_loss_db: float = 3.0         # perda de um evento a partir da qual há falha de serviço (igual ao simulador)
    default_horizon_days: int = 7     # H, quando o dataset não o indica (dados reais)
    alert_window_days: int = 14       # só há alertas para fibras medidas nos últimos N dias do dataset

    # ---------- derivados ----------
    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def is_simulated(self) -> bool:
        return self.data_source == "synthetic"

    @property
    def data_path(self) -> Path:
        return self.data_dir or (PROJECT_ROOT / "data")

    @property
    def synthetic_csv(self) -> Path:
        return self.data_path / "synthetic" / "synthetic_measurements.csv"

    @property
    def synthetic_meta(self) -> Path:
        return self.data_path / "synthetic" / "synthetic_meta.json"

    @property
    def horizon_days(self) -> int:
        """H da previsão: o do simulador (synthetic_meta.json) ou o valor por defeito."""
        if self.data_source == "synthetic" and self.synthetic_meta.exists():
            try:
                cfg = json.loads(self.synthetic_meta.read_text(encoding="utf-8")).get("config", {})
                return int(cfg.get("horizon_days", self.default_horizon_days))
            except (ValueError, OSError):
                pass
        return self.default_horizon_days

    @property
    def db_path(self) -> Path:
        """Base SQLite da fonte activa (data/synthetic/otdr.sqlite ou data/real/otdr.sqlite)."""
        return self.data_path / self.data_source / "otdr.sqlite"

    @property
    def real_dir(self) -> Path:
        return self.data_path / "real"

    @property
    def artifacts_dir(self) -> Path:
        return BACKEND_DIR / "ml" / "artifacts"


@lru_cache
def get_settings() -> Settings:
    return Settings()
