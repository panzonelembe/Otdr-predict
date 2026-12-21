"""Testes da referência de risco (regras), de /risk e de /alerts. Correr: python -m pytest -q"""
import numpy as np
import pandas as pd
import pytest
from fastapi.testclient import TestClient

from app.config import Settings, get_settings
from app.main import app
from ml.models.baseline import assess_fiber
from tests.test_fibers import _write

H, FAIL = 7, 3.0


def serie(vals, types=None):
    n = len(vals)
    return pd.DataFrame({
        "fiber_id": "FX",
        "timestamp": pd.date_range("2026-01-01", periods=n, freq="D"),
        "max_event_loss_db": np.asarray(vals, dtype=float),
        "event_type": types or ["normal"] * n,
    })


def avalia(vals, types=None):
    return assess_fiber(serie(vals, types), H, FAIL)


# ----------------------------- regras (unidades) -----------------------------
def test_fibra_saudavel_com_ruido_e_baixa():
    rng = np.random.default_rng(0)
    r = avalia(0.2 + 0.05 * rng.standard_normal(60))
    assert r["risk_level"] == "low" and r["risk_score"] < 0.35
    assert "Sem sinais" in r["reasons"][0]


def test_evento_anomalo_mas_estavel_nao_e_risco():
    r = avalia([0.8] * 40)
    assert r["risk_level"] == "low" and "estável" in r["reasons"][0]


def test_perda_a_subir_devagar_e_medio():
    r = avalia(0.2 + 0.03 * np.arange(30))
    assert r["risk_level"] == "medium" and 0.35 <= r["risk_score"] < 0.7
    assert r["metrics"]["slope_db_per_day"] == pytest.approx(0.03, abs=0.005)


def test_perto_do_limite_e_a_subir_e_alto_com_dias_previstos():
    r = avalia(0.2 + 0.08 * np.arange(33))
    assert r["risk_level"] == "high" and 0.7 <= r["risk_score"] < 1.0
    assert 0 < r["metrics"]["days_to_threshold"] <= H
    assert any("cerca de" in m for m in r["reasons"])


def test_limite_atingido_ou_corte_e_falha():
    r = avalia(list(0.2 + 0.1 * np.arange(28)) + [3.0])
    assert r["risk_level"] == "failed" and r["risk_score"] == 1.0
    corte = avalia([0.2] * 20 + [40.0], ["normal"] * 20 + ["fiber_cut"])
    assert corte["risk_level"] == "failed" and "corte" in corte["reasons"][0]


def test_escuta_nao_e_degradacao_progressiva():
    vals = [0.2] * 20 + [0.9] * 20
    r = avalia(vals, ["normal"] * 20 + ["fiber_tapping"] * 20)
    assert r["risk_level"] == "low" and "escuta" in r["reasons"][0]
    assert r["event_since"] == pd.Timestamp("2026-01-21")


def test_degradacao_reparada_volta_a_baixo():
    vals = list(0.2 + 0.05 * np.arange(30)) + [0.2] * 10
    assert avalia(vals)["risk_level"] == "low"


def test_escaloes_do_score_sao_coerentes():
    niveis = {
        "low": avalia([0.2] * 30), "medium": avalia(0.2 + 0.03 * np.arange(30)),
        "high": avalia(0.2 + 0.08 * np.arange(33)), "failed": avalia([0.2] * 20 + [3.2]),
    }
    s = [niveis[k]["risk_score"] for k in ("low", "medium", "high", "failed")]
    assert s == sorted(s) and s[0] < 0.35 <= s[1] < 0.7 <= s[2] < 1.0 == s[3]


# ----------------------------- API -----------------------------
@pytest.fixture()
def api(tmp_path):
    csv, df = _write(tmp_path, 80, seed=3, n_days=120)
    app.dependency_overrides[get_settings] = lambda: Settings(data_source="synthetic", data_dir=tmp_path)
    yield TestClient(app), df
    app.dependency_overrides.clear()


def test_lista_vem_por_risco_e_com_contagens(api):
    client, _ = api
    b = client.get("/fibers?limit=500").json()
    assert b["total"] == 80 == sum(b["counts"].values())
    assert set(b["counts"]) == {"low", "medium", "high", "failed"}
    scores = [i["risk"]["score"] for i in b["items"]]
    assert scores == sorted(scores, reverse=True)
    assert all(i["risk"]["method"] == "rules" and i["risk"]["reasons"] for i in b["items"])
    assert b["items"][0]["risk"]["horizon_days"] == 7


def test_filtro_por_nivel(api):
    client, _ = api
    b = client.get("/fibers?level=failed&limit=500").json()
    assert b["total"] == b["counts"]["failed"] > 0
    assert all(i["risk"]["level"] == "failed" for i in b["items"])
    assert client.get("/fibers?level=banana").status_code == 422


def test_fibras_que_falharam_na_janela_sao_marcadas_como_falhadas(api):
    client, df = api
    falharam = df[df["gt_is_failure_row"] == 1]["fiber_id"].unique()
    assert len(falharam) > 0
    for fid in falharam:
        assert client.get(f"/fibers/{fid}/risk").json()["level"] == "failed", fid


def test_nenhuma_fibra_saudavel_sai_como_alta_ou_falhada(api):
    client, df = api
    saudaveis = df[df["gt_scenario"].isin(["healthy", "stable_event", "tapping", "degrade_repaired"])]["fiber_id"].unique()
    for fid in saudaveis:
        assert client.get(f"/fibers/{fid}/risk").json()["level"] in ("low", "medium"), fid


def test_risco_de_uma_fibra(api):
    client, _ = api
    r = client.get("/fibers/F001/risk")
    assert r.status_code == 200 and "NaN" not in r.text
    b = r.json()
    assert b["fiber_id"] == "F001" and b["fail_loss_db"] == 3.0 and b["method"] == "rules"
    assert {"current_event_loss_db", "slope_db_per_day", "days_to_threshold"} == set(b["metrics"])
    assert client.get("/fibers/F001").json()["risk"]["level"] == b["level"]
    assert client.get("/fibers/NAO_EXISTE/risk").status_code == 404


def test_alertas_ordenados_e_dentro_da_janela(api):
    client, df = api
    b = client.get("/alerts").json()
    as_of = pd.Timestamp(b["as_of"])
    assert as_of == pd.to_datetime(df["timestamp"]).max() and b["window_days"] == 14
    assert b["total"] == len(b["items"]) > 0
    ordem = {"critical": 0, "high": 1, "medium": 2}
    chaves = [(ordem[i["severity"]], -i["risk_score"], i["fiber_id"]) for i in b["items"]]
    assert chaves == sorted(chaves)
    assert len({i["fiber_id"] for i in b["items"]}) == b["total"]            # um alerta por fibra
    assert all(pd.Timestamp(i["timestamp"]) >= as_of - pd.Timedelta(days=14) for i in b["items"])
    assert all((i["severity"] == "critical") == (i["kind"] == "failure") for i in b["items"])


def test_falhas_recentes_geram_alerta_critico_e_antigas_nao(api):
    client, df = api
    df = df.assign(timestamp=pd.to_datetime(df["timestamp"]))
    as_of = df["timestamp"].max()
    falhas = df[df["gt_is_failure_row"] == 1].set_index("fiber_id")["timestamp"]
    criticos = {i["fiber_id"] for i in client.get("/alerts?severity=critical").json()["items"]}
    recentes = {f for f, t in falhas.items() if t >= as_of - pd.Timedelta(days=14)}
    antigas = {f for f, t in falhas.items() if t < as_of - pd.Timedelta(days=14)}
    assert recentes and recentes == criticos
    assert antigas and not antigas & criticos          # falha antiga é histórico, não alerta


def test_janela_e_severidade_nos_alertas(api):
    client, _ = api
    curto = client.get("/alerts?days=3").json()
    longo = client.get("/alerts?days=60").json()
    assert curto["total"] <= client.get("/alerts").json()["total"] <= longo["total"]
    assert all(i["severity"] == "medium" for i in client.get("/alerts?severity=medium").json()["items"])
    assert client.get("/alerts?severity=banana").status_code == 422
    assert client.get("/alerts?days=0").status_code == 422


def test_sem_dados_alertas_vazios(tmp_path):
    app.dependency_overrides[get_settings] = lambda: Settings(data_source="real", data_dir=tmp_path)
    try:
        c = TestClient(app)
        assert c.get("/alerts").json()["total"] == 0
        assert c.get("/fibers/F001/risk").status_code == 404
    finally:
        app.dependency_overrides.clear()
