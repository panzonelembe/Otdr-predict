"""Testes da ligação do modelo à API (ml.serving) e da calibração."""
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest
from sklearn.ensemble import RandomForestClassifier
from sklearn.isotonic import IsotonicRegression

from ml.data import TARGET, label_from_failures
from ml.evaluate import ece, threshold_for_fa_rate
from ml.features import FeatureConfig, build_features, feature_columns
from ml.models.baseline import assess_all
from ml.serving import apply_model, maybe_apply_model
from tests.test_ml_pipeline import _fake

H = 7


@pytest.fixture(scope="module")
def world():
    df = _fake(n_fibers=14, n_days=70, seed=3)
    # F00 e F03 degradam e falham ao fim de ~45 dias
    fails = {f: pd.Timestamp("2026-01-01 03:00") + pd.Timedelta(days=45) for f in ("F00", "F03")}
    lab = label_from_failures(df, fails, H)
    feats = build_features(lab, FeatureConfig())
    cols = feature_columns(feats)
    y = lab[TARGET].to_numpy()
    rf = RandomForestClassifier(n_estimators=40, min_samples_leaf=3, random_state=0, class_weight="balanced")
    rf.fit(feats[cols].to_numpy(), y)
    raw = rf.predict_proba(feats[cols].to_numpy())[:, 1]
    iso = IsotonicRegression(y_min=0, y_max=1, out_of_bounds="clip").fit(raw, y)
    bundle = {"model": rf, "calibrator": iso, "features": cols, "feature_config": FeatureConfig(),
              "threshold_high": 0.5, "threshold_medium": 0.25, "horizon_days": H}
    return df, bundle


def _rules(df):
    return assess_all(df, H, 3.0)


def test_modelo_devolve_probabilidades_e_mantem_o_formato(world):
    df, bundle = world
    rules = _rules(df)
    out = apply_model(df, rules, bundle)
    assert set(out) == set(rules)
    for fid, r in out.items():
        assert set(r) == set(rules[fid])           # mesmas chaves
        assert 0.0 <= r["risk_score"] <= 1.0
        assert r["risk_level"] in ("low", "medium", "high", "failed")
        if r["risk_level"] != "failed":
            assert r["method"] == "ml_model" and r["reasons"]


def test_fibra_falhada_mantem_o_resultado_das_regras(world):
    df, bundle = world
    d = df.copy()
    idx = d.index[d["fiber_id"] == "F01"][-1]
    d.loc[idx, "max_event_loss_db"] = 3.5
    rules = _rules(d)
    assert rules["F01"]["risk_level"] == "failed"
    assert apply_model(d, rules, bundle)["F01"] == rules["F01"]


def test_sem_ml_configurado_devolve_as_regras(world):
    df, _ = world
    rules = _rules(df)
    assert maybe_apply_model(SimpleNamespace(risk_method="rules"), df, rules) is rules


def test_sem_modelo_treinado_volta_as_regras(world, tmp_path):
    df, _ = world
    rules = _rules(df)
    s = SimpleNamespace(risk_method="ml_model", artifacts_dir=tmp_path, model_name="xgboost", horizon_days=H)
    assert maybe_apply_model(s, df, rules) is rules


def test_modelo_com_outro_horizonte_volta_as_regras(world, tmp_path, monkeypatch):
    df, bundle = world
    rules = _rules(df)
    import ml.serving as sv
    monkeypatch.setattr(sv, "load_bundle", lambda *a, **k: bundle)
    s = SimpleNamespace(risk_method="ml_model", artifacts_dir=tmp_path, model_name="x", horizon_days=14)
    assert maybe_apply_model(s, df, rules) is rules
    s.horizon_days = H
    assert maybe_apply_model(s, df, rules) is not rules


def test_erro_no_modelo_nao_rebenta_a_api(world, monkeypatch):
    df, _ = world
    rules = _rules(df)
    import ml.serving as sv
    monkeypatch.setattr(sv, "load_bundle", lambda *a, **k: {"horizon_days": H})   # bundle incompleto
    s = SimpleNamespace(risk_method="ml_model", artifacts_dir=".", model_name="x", horizon_days=H)
    assert maybe_apply_model(s, df, rules) is rules


def test_limiar_a_igual_taxa_de_falsos_alarmes():
    rng = np.random.default_rng(0)
    score = rng.random(10000)
    neg = np.ones(10000, dtype=bool)
    thr = threshold_for_fa_rate(score, neg, 0.05)
    assert (score > thr).mean() <= 0.05 + 1e-9 and (score > thr).mean() > 0.04
    assert (score > threshold_for_fa_rate(score, neg, 0.0)).sum() == 0


def test_ece_zero_se_calibrado_e_alto_se_nao():
    rng = np.random.default_rng(1)
    p = rng.random(20000)
    y = (rng.random(20000) < p).astype(int)
    assert ece(y, p) < 0.03
    assert ece(y, np.clip(p * 0.2, 0, 1)) > 0.2
