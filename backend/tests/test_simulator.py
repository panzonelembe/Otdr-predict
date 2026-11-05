"""Testes de sanidade do simulador. Correr (a partir de backend/): python -m pytest -q"""
from dataclasses import replace

import pandas as pd

from ml.simulator.generate import CONTRACT_COLUMNS, GT_COLUMNS, generate_dataset
from ml.simulator.params import Config

CFG = replace(Config(), n_fibers=60, n_days=120, seed=1)


def _df():
    return generate_dataset(CFG)[0]


def test_colunas_do_contrato():
    df = _df()
    assert list(df.columns[: len(CONTRACT_COLUMNS)]) == CONTRACT_COLUMNS
    assert set(GT_COLUMNS) <= set(df.columns)


def test_reproduzivel_com_a_mesma_seed():
    a, b = _df(), _df()
    pd.testing.assert_frame_equal(a, b)


def test_nenhuma_medicao_depois_da_falha():
    df = _df()
    for fid, g in df.groupby("fiber_id"):
        fail_rows = g[g.gt_is_failure_row == 1]
        if len(fail_rows):
            assert g.timestamp.max() == fail_rows.timestamp.iloc[0], fid


def test_rotulos_consistentes_com_o_horizonte():
    df = _df()
    d = df.gt_days_to_failure
    esperado = ((d >= 0) & (d <= CFG.horizon_days)).astype(int)
    assert (df.failure_within_h == esperado).all()


def test_fibras_sem_falha_nunca_tem_rotulo_positivo():
    df = _df()
    sem = df.groupby("fiber_id").gt_days_to_failure.transform(lambda s: s.notna().any()) == False  # noqa: E712
    assert df[sem].failure_within_h.sum() == 0


def test_ha_positivos_e_negativos_e_valores_validos():
    df = _df()
    assert 0 < df.failure_within_h.mean() < 0.2
    assert df.snr_db.between(0, 40).all()
    assert df.total_loss_db.notna().all()
    assert set(df.event_type) <= {"normal", "fiber_tapping", "bad_splice",
                                  "bending_event", "dirty_connector", "fiber_cut"}
