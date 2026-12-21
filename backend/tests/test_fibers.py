"""Testes do acesso a dados e das rotas de fibras. Correr (a partir de backend/): python -m pytest -q"""
import json
import os
from dataclasses import replace

import pytest
from fastapi.testclient import TestClient

from app.config import Settings, get_settings
from app.db import MEASUREMENT_COLUMNS
from app.main import app
from ml.simulator.generate import CONTRACT_COLUMNS, generate_dataset
from ml.simulator.params import Config


def _write(tmp_path, n_fibers, seed=3, n_days=60):
    df, meta = generate_dataset(replace(Config(), n_fibers=n_fibers, n_days=n_days, seed=seed))
    d = tmp_path / "synthetic"
    d.mkdir(exist_ok=True)
    csv = d / "synthetic_measurements.csv"
    df.to_csv(csv, index=False)
    (d / "synthetic_meta.json").write_text(json.dumps(meta), encoding="utf-8")
    return csv, df


@pytest.fixture()
def api(tmp_path):
    csv, df = _write(tmp_path, 30)
    app.dependency_overrides[get_settings] = lambda: Settings(data_source="synthetic", data_dir=tmp_path)
    yield TestClient(app), df, csv
    app.dependency_overrides.clear()


def test_colunas_da_base_seguem_o_contrato_do_simulador():
    assert MEASUREMENT_COLUMNS == CONTRACT_COLUMNS


def test_lista_todas_as_fibras_ordenadas_pela_maior_subida_de_perda(api):
    client, _, _ = api
    body = client.get("/fibers?limit=500&sort=delta_loss").json()
    assert body["total"] == 30 and len(body["items"]) == 30
    deltas = [i["last"]["delta_loss_db"] for i in body["items"]]
    assert deltas == sorted(deltas, reverse=True)
    assert all(i["risk"] is not None for i in body["items"])


def test_paginacao(api):
    client, _, _ = api
    p1 = client.get("/fibers?limit=10&offset=0&sort=fiber_id").json()
    p2 = client.get("/fibers?limit=10&offset=10&sort=fiber_id").json()
    ids1 = [i["fiber_id"] for i in p1["items"]]
    ids2 = [i["fiber_id"] for i in p2["items"]]
    assert len(ids1) == len(ids2) == 10 and not set(ids1) & set(ids2)
    assert ids1 == sorted(ids1) and p1["total"] == 30


def test_filtros(api):
    client, df, _ = api
    last = df.sort_values("timestamp").groupby("fiber_id").tail(1)
    esperado = int((last["event_type"] == "normal").sum())
    body = client.get("/fibers?event_type=normal&limit=500").json()
    assert body["total"] == esperado
    assert all(i["last"]["event_type"] == "normal" for i in body["items"])
    assert client.get("/fibers?q=F00").json()["total"] == 9      # F001..F009
    assert client.get("/fibers?event_type=invalido").status_code == 422


def test_detalhe_e_404(api):
    client, _, _ = api
    r = client.get("/fibers/F001")
    assert r.status_code == 200
    body = r.json()
    assert body["fiber_id"] == "F001" and body["n_measurements"] > 0
    assert body["last"]["timestamp"] == body["last_timestamp"]
    assert client.get("/fibers/NAO_EXISTE").status_code == 404
    assert client.get("/fibers/NAO_EXISTE/measurements").status_code == 404


def test_medicoes_em_ordem_cronologica_sem_campos_proibidos_nem_nan(api):
    client, _, _ = api
    r = client.get("/fibers/F001/measurements")
    assert r.status_code == 200 and "NaN" not in r.text
    body = r.json()
    ts = [m["timestamp"] for m in body["items"]]
    assert ts == sorted(ts) and body["total"] == len(ts)
    proibidos = {"failure_within_h", "gt_scenario", "gt_days_to_failure", "gt_is_failure_row"}
    assert not proibidos & set(body["items"][0])
    assert abs(body["items"][0]["delta_loss_db"]) < 1.0         # o início está perto da referência


def test_limit_devolve_as_mais_recentes_e_intervalo_de_datas(api):
    client, _, _ = api
    todos = client.get("/fibers/F001/measurements").json()
    ult = client.get("/fibers/F001/measurements?limit=5").json()
    assert len(ult["items"]) == 5 and ult["total"] == todos["total"]
    assert ult["items"] == todos["items"][-5:]
    dia = todos["items"][3]["timestamp"][:10]
    um = client.get(f"/fibers/F001/measurements?start={dia}&end={dia}").json()
    assert um["total"] == 1 and um["items"][0]["timestamp"].startswith(dia)


def test_meta_usa_a_base_e_o_json_do_simulador(api):
    client, _, _ = api
    body = client.get("/meta").json()
    assert body["is_simulated"] is True and body["data_available"] is True
    assert body["dataset"]["n_fibers"] == 30 and body["dataset"]["horizon_days"] == 7
    assert body["dataset"]["start_date"] == "2026-01-01"


def test_base_e_reconstruida_quando_o_csv_e_regenerado(api, tmp_path):
    client, _, csv = api
    assert client.get("/fibers").json()["total"] == 30
    novo, _ = generate_dataset(replace(Config(), n_fibers=12, n_days=60, seed=9))
    novo.to_csv(csv, index=False)
    t = csv.stat().st_mtime + 10
    os.utime(csv, (t, t))
    assert client.get("/fibers").json()["total"] == 12


def test_fonte_real_sem_dados_devolve_lista_vazia(tmp_path):
    app.dependency_overrides[get_settings] = lambda: Settings(data_source="real", data_dir=tmp_path)
    try:
        client = TestClient(app)
        assert client.get("/fibers").json() == {"total": 0, "counts": {}, "items": []}
        assert client.get("/fibers/F001").status_code == 404
    finally:
        app.dependency_overrides.clear()
