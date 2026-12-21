"""
Treino e avaliação (a partir de backend/):

    python -m ml.train --seeds 20 --split fiber          # avaliação, 20 divisões de fibras
    python -m ml.train --seeds 20 --split fiber_time     # idem, com corte por data + embargo
    python -m ml.train --final xgboost --skip-eval       # treina em TODAS as fibras, calibra e grava o modelo

Modelos: random_forest e xgboost, mais a referência por regras (baseline.py), no MESMO conjunto de teste.
Para cada modelo há duas linhas: o limiar que maximiza o F1 (escolhido só no treino) e `modelo@FA_regras`,
com o limiar posto ao MESMO nível de falsos alarmes das regras (também escolhido só no treino).
As previsões são calibradas com regressão isotónica sobre previsões fora-da-dobra (por fibra).
"""
from __future__ import annotations

import argparse
import json
from datetime import datetime
from typing import Callable, Dict, List, Optional

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.isotonic import IsotonicRegression
from sklearn.metrics import brier_score_loss
from sklearn.model_selection import StratifiedGroupKFold

from .data import ARTIFACTS_DIR, TARGET, load_synthetic, synthetic_horizon
from .evaluate import alert_metrics, best_f1_threshold, ece, row_metrics, threshold_for_fa_rate
from .features import FeatureConfig, build_features, feature_columns
from .rules_eval import rules_scores
from .splits import split_masks

MEDIUM_FRACTION = 0.5   # nível "médio" = probabilidade >= 50% do limiar de alerta (convenção do painel)


def _spw(y: np.ndarray) -> float:
    pos = max(int(y.sum()), 1)
    return (len(y) - pos) / pos


def _rf(y: np.ndarray, seed: int):
    return RandomForestClassifier(n_estimators=300, min_samples_leaf=5, max_features="sqrt",
                                  class_weight="balanced_subsample", n_jobs=-1, random_state=seed)


def _xgb(y: np.ndarray, seed: int):
    from xgboost import XGBClassifier
    return XGBClassifier(n_estimators=300, max_depth=4, learning_rate=0.05, subsample=0.8,
                         colsample_bytree=0.8, scale_pos_weight=_spw(y), eval_metric="aucpr",
                         n_jobs=-1, random_state=seed, verbosity=0)


FACTORIES: Dict[str, Callable] = {"random_forest": _rf, "xgboost": _xgb}


def oof_scores(factory: Callable, X: np.ndarray, y: np.ndarray, groups: np.ndarray,
               seed: int, n_splits: int = 4) -> np.ndarray:
    """Previsões fora-da-dobra (dobras por fibra): cada linha é prevista por um modelo que não viu a sua fibra."""
    oof = np.zeros(len(y))
    cv = StratifiedGroupKFold(n_splits=n_splits, shuffle=True, random_state=seed)
    for tr, va in cv.split(X, y, groups):
        if y[tr].sum() == 0:
            continue
        oof[va] = factory(y[tr], seed).fit(X[tr], y[tr]).predict_proba(X[va])[:, 1]
    return oof


def fit_calibrator(oof: np.ndarray, y: np.ndarray) -> IsotonicRegression:
    return IsotonicRegression(y_min=0.0, y_max=1.0, out_of_bounds="clip").fit(oof, y)


def _pack(base, name, thr, y, score, pred, mte, fte, lookback, p=None) -> dict:
    return {**base, "model": name, "threshold": thr, **row_metrics(y, score, pred),
            **alert_metrics(mte, pred, fte, lookback),
            "brier": brier_score_loss(y, p) if p is not None else np.nan,
            "ece": ece(y, p) if p is not None else np.nan}


def run_experiment(df, feats, cols, failures, rules, seed, mode, test_frac, horizon,
                   models: List[str], lookback_days: int) -> List[dict]:
    meta = df[["fiber_id", "timestamp", TARGET]]
    tr, te, info = split_masks(meta, mode, test_frac, seed, horizon)
    X, y, g = feats[cols].to_numpy(), df[TARGET].to_numpy(), df["fiber_id"].to_numpy()
    mte = meta[te]
    fte = {f: t for f, t in failures.items() if f in set(mte["fiber_id"])}
    base = {"seed": seed, "split": mode, "n_test_rows": int(te.sum()), "n_test_pos": int(y[te].sum()),
            "n_train_pos": int(y[tr].sum()), **{k: v for k, v in info.items() if k.startswith("n_")}}
    neg_tr = (meta[tr].groupby("fiber_id")[TARGET].transform("max").to_numpy() == 0)
    rules_fa = float(rules.loc[tr, "rules_alert"].to_numpy()[neg_tr].mean()) if rules is not None else None

    rows = []
    for name in models:
        f = FACTORIES[name]
        oof = oof_scores(f, X[tr], y[tr], g[tr], seed)
        thr = best_f1_threshold(y[tr], oof)
        iso = fit_calibrator(oof, y[tr])
        score = f(y[tr], seed).fit(X[tr], y[tr]).predict_proba(X[te])[:, 1]
        rows.append(_pack(base, name, thr, y[te], score, (score >= thr).astype(int), mte, fte,
                          lookback_days, p=iso.predict(score)))
        if rules_fa is not None:
            thr_fa = threshold_for_fa_rate(oof, neg_tr, rules_fa)
            rows.append(_pack(base, f"{name}@FA_regras", thr_fa, y[te], score, (score > thr_fa).astype(int),
                              mte, fte, lookback_days))
    if rules is not None:
        rs, ra = rules.loc[te, "rules_score"].to_numpy(), rules.loc[te, "rules_alert"].to_numpy()
        rows.append(_pack(base, "rules", np.nan, y[te], rs, ra, mte, fte, lookback_days))
    return rows


def train_final(df, feats, cols, name: str, seed: int, horizon: int, fail_loss: float,
                fcfg: FeatureConfig, source: str) -> dict:
    X, y, g = feats[cols].to_numpy(), df[TARGET].to_numpy(), df["fiber_id"].to_numpy()
    f = FACTORIES[name]
    oof = oof_scores(f, X, y, g, seed)
    iso = fit_calibrator(oof, y)
    cal = iso.predict(oof)
    thr_high = best_f1_threshold(y, cal)
    model = f(y, seed).fit(X, y)
    bundle = {
        "model": model, "calibrator": iso, "features": cols, "feature_config": fcfg,
        "threshold_high": float(thr_high), "threshold_medium": float(MEDIUM_FRACTION * thr_high),
        "horizon_days": horizon, "fail_loss_db": fail_loss, "model_name": name, "trained_on": source,
        "n_rows": len(df), "n_pos": int(y.sum()), "brier_oof": float(brier_score_loss(y, cal)),
        "ece_oof": ece(y, cal), "created": datetime.now().isoformat(timespec="seconds"),
    }
    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)
    path = ARTIFACTS_DIR / f"model_{name}.joblib"
    joblib.dump(bundle, path)
    (ARTIFACTS_DIR / f"model_{name}.json").write_text(json.dumps(
        {k: v for k, v in bundle.items() if k not in ("model", "calibrator", "feature_config")},
        indent=2, default=str))
    imp = getattr(model, "feature_importances_", None)
    if imp is not None:
        top = pd.Series(imp, index=cols).sort_values(ascending=False)
        top.to_csv(ARTIFACTS_DIR / f"importance_{name}.csv", header=["importance"])
        print("\nCaracterísticas mais importantes:\n" + top.head(10).round(4).to_string())
    print(f"\nModelo gravado em {path}\n  treinado em dados '{source}' | limiar alto (prob. calibrada) = "
          f"{thr_high:.3f} | médio = {MEDIUM_FRACTION * thr_high:.3f} | Brier OOF = {bundle['brier_oof']:.4f}")
    return bundle


def main(argv: Optional[List[str]] = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--csv", default=None)
    ap.add_argument("--horizon", type=int, default=None)
    ap.add_argument("--fail-loss", type=float, default=3.0)
    ap.add_argument("--seeds", type=int, default=5)
    ap.add_argument("--split", choices=["fiber", "fiber_time"], default="fiber")
    ap.add_argument("--test-frac", type=float, default=0.3)
    ap.add_argument("--models", nargs="+", default=list(FACTORIES), choices=list(FACTORIES))
    ap.add_argument("--lookback-days", type=int, default=30)
    ap.add_argument("--no-rules", action="store_true")
    ap.add_argument("--drop", nargs="*", default=["fiber_length_km", "n_obs"],
                    help="características a excluir (atalhos que identificam a fibra ou o momento)")
    ap.add_argument("--final", choices=list(FACTORIES), default=None)
    ap.add_argument("--skip-eval", action="store_true", help="só treinar o modelo final")
    a = ap.parse_args(argv)

    horizon = a.horizon or synthetic_horizon()
    fcfg = FeatureConfig()
    df, failures = load_synthetic(a.csv)
    print(f"{len(df)} medições, {df['fiber_id'].nunique()} fibras, {int(df[TARGET].sum())} positivas, "
          f"{len(failures)} falhas observadas, H={horizon}")
    feats = build_features(df, fcfg)
    cols = [c for c in feature_columns(feats) if c not in set(a.drop)]
    print(f"{len(cols)} características (excluídas: {a.drop})")

    if not a.skip_eval:
        rules = None if a.no_rules else rules_scores(df, horizon, a.fail_loss)
        rows: List[dict] = []
        for seed in range(a.seeds):
            rows += run_experiment(df, feats, cols, failures, rules, seed, a.split, a.test_frac, horizon,
                                   a.models, a.lookback_days)
            print(f"  divisão {seed + 1}/{a.seeds} feita")
        res = pd.DataFrame(rows)
        ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)
        res.to_csv(ARTIFACTS_DIR / f"results_{a.split}.csv", index=False)
        metrics = ["precision", "recall", "f1", "auc_pr", "detect_rate", "lead_median_days",
                   "fa_fiber_rate", "fa_per_1000_rows", "brier", "ece"]
        print(f"\nResultados (média entre {a.seeds} divisões, split={a.split}; DADOS SIMULADOS):\n")
        print(res.groupby("model")[metrics].mean().round(3).to_string())
        print("\nPara a comparação pareada: python -m ml.compare --split " + a.split)
    if a.final:
        train_final(df, feats, cols, a.final, 0, horizon, a.fail_loss, fcfg, "synthetic")


if __name__ == "__main__":
    main()
