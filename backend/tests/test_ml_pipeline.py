"""Testes do pipeline de ML: causalidade das características, divisão por fibra, rótulos e métricas."""
import numpy as np
import pandas as pd

from ml.data import TARGET, label_from_failures, sort_measurements
from ml.evaluate import alert_metrics, best_f1_threshold
from ml.features import FeatureConfig, build_features, feature_columns
from ml.splits import split_masks


def _fake(n_fibers=12, n_days=60, seed=0):
    rng = np.random.default_rng(seed)
    rows = []
    for i in range(n_fibers):
        fid = f"F{i:02d}"
        for d in range(n_days):
            if rng.random() < 0.05:
                continue
            ev = 0.2 + 0.02 * rng.standard_normal() + (0.05 * max(d - 30, 0) if i % 3 == 0 else 0)
            rows.append(dict(
                fiber_id=fid, timestamp=pd.Timestamp("2026-01-01 03:00") + pd.Timedelta(days=d),
                fiber_length_km=10.0, wavelength_nm=1650, pulse_ns=int(rng.choice([10, 30])),
                snr_db=20 + rng.standard_normal(), total_loss_db=4 + ev, n_events=4,
                max_event_loss_db=ev, max_reflectance_db=-46.0, event_position_m=500.0,
                event_type="normal" if ev < 0.3 else "bending_event"))
    return sort_measurements(pd.DataFrame(rows))


def test_features_sao_causais_o_futuro_nao_muda_o_passado():
    df = _fake()
    full = build_features(df)
    fid = df["fiber_id"].iloc[0]
    g = df[df["fiber_id"] == fid]
    k = 30
    cut = pd.concat([g.iloc[:k], df[df["fiber_id"] != fid]])
    cut = sort_measurements(cut)
    part = build_features(cut)
    a = full[full["fiber_id"] == fid].iloc[:k][feature_columns(full)].to_numpy()
    b = part[part["fiber_id"] == fid][feature_columns(part)].to_numpy()
    np.testing.assert_allclose(a, b)


def test_alterar_o_futuro_nao_altera_as_features_do_passado():
    df = _fake()
    fid = df["fiber_id"].iloc[0]
    idx = df.index[df["fiber_id"] == fid]
    mod = df.copy()
    mod.loc[idx[40:], "max_event_loss_db"] *= 50
    mod.loc[idx[40:], "total_loss_db"] *= 50
    fa, fb = build_features(df), build_features(mod)
    cols = feature_columns(fa)
    np.testing.assert_allclose(fa.loc[idx[:40], cols].to_numpy(), fb.loc[idx[:40], cols].to_numpy())


def test_features_sem_nan_nem_colunas_proibidas():
    f = build_features(_fake())
    cols = feature_columns(f)
    assert not f[cols].isna().any().any()
    assert not any(c.startswith("gt_") or c in ("fiber_id", "timestamp", TARGET, "wavelength_nm") for c in cols)


def test_divisao_por_fibra_sem_sobreposicao_e_com_embargo():
    df = _fake(n_fibers=20)
    df[TARGET] = (df["fiber_id"].str[1:].astype(int) % 3 == 0).astype(int)
    meta = df[["fiber_id", "timestamp", TARGET]]
    tr, te, _ = split_masks(meta, "fiber", 0.3, seed=1)
    assert not (set(meta.loc[tr, "fiber_id"]) & set(meta.loc[te, "fiber_id"]))
    tr, te, info = split_masks(meta, "fiber_time", 0.3, seed=1, horizon_days=7)
    cutoff = pd.Timestamp(info["cutoff"])
    assert meta.loc[tr, "timestamp"].max() <= cutoff - pd.Timedelta(days=7)
    assert meta.loc[te, "timestamp"].min() >= cutoff


def test_rotulos_e_remocao_das_medicoes_depois_da_falha():
    df = _fake(n_fibers=2, n_days=40)
    ft = pd.Timestamp("2026-01-21 03:00")
    out = label_from_failures(df, {"F00": ft}, horizon_days=7)
    f0 = out[out["fiber_id"] == "F00"]
    assert (f0["timestamp"] < ft).all()
    dtf = (ft - f0["timestamp"]).dt.days
    assert (f0[TARGET] == ((dtf >= 0) & (dtf <= 7)).astype(int)).all()
    assert out[out["fiber_id"] == "F01"][TARGET].sum() == 0


def test_antecedencia_e_falsos_alarmes():
    ts = [pd.Timestamp("2026-01-01") + pd.Timedelta(days=d) for d in range(20)]
    meta = pd.DataFrame({"fiber_id": ["A"] * 20 + ["B"] * 20, "timestamp": ts + ts,
                         TARGET: [0] * 13 + [1] * 7 + [0] * 20})
    pred = np.zeros(40, dtype=int)
    pred[15] = 1          # alerta em A, 5 dias antes da falha
    pred[25] = 1          # falso alarme em B
    m = alert_metrics(meta, pred, {"A": pd.Timestamp("2026-01-21")}, lookback_days=30)
    assert m["n_failures"] == 1 and m["detect_rate"] == 1.0 and m["lead_median_days"] == 5.0
    assert m["fa_fiber_rate"] == 1.0


def test_limiar_otimo_separa_classes_perfeitas():
    y = np.array([0, 0, 0, 1, 1])
    s = np.array([0.1, 0.2, 0.3, 0.8, 0.9])
    assert 0.3 < best_f1_threshold(y, s) <= 0.8
