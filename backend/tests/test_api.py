"""Testes da API. Correr (a partir de backend/): python -m pytest -q"""
from fastapi.testclient import TestClient

from app.config import Settings, get_settings
from app.main import app

client = TestClient(app)


def _override(**kw):
    app.dependency_overrides[get_settings] = lambda: Settings(**kw)


def teardown_function():
    app.dependency_overrides.clear()


def test_health():
    r = client.get("/health")
    assert r.status_code == 200 and r.json() == {"status": "ok"}


def test_meta_sintetico_mostra_aviso_e_dataset():
    _override(data_source="synthetic")
    body = client.get("/meta").json()
    assert body["is_simulated"] is True
    assert "simulados" in body["warning"].lower()
    assert body["data_available"] is True
    assert body["dataset"]["n_fibers"] > 0 and body["dataset"]["horizon_days"] == 7


def test_meta_real_nao_tem_aviso():
    _override(data_source="real")
    body = client.get("/meta").json()
    assert body["is_simulated"] is False and body["warning"] is None
    assert body["data_available"] is False


def test_meta_sem_ficheiro_dá_dica(tmp_path):
    _override(data_source="synthetic", data_dir=tmp_path)
    body = client.get("/meta").json()
    assert body["data_available"] is False and "generate" in body["hint"]


def test_cors_permite_o_front_local():
    r = client.options("/meta", headers={"Origin": "http://localhost:3000",
                                         "Access-Control-Request-Method": "GET"})
    assert r.headers.get("access-control-allow-origin") == "http://localhost:3000"
