#!/usr/bin/env python3
"""
Gera as curvas ROC, Precision-Recall e Matrizes de Confusão (Figura 3.9)
a partir de uma divisão temporal representativa do pipeline (split=fiber_time).
"""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.metrics import roc_curve, auc, precision_recall_curve, average_precision_score, confusion_matrix

PROJECT_ROOT = Path(__file__).resolve().parents[3]
BACKEND_DIR = PROJECT_ROOT / "backend"
FIG_DIR = PROJECT_ROOT / "docs" / "capitulo3" / "figuras"
FIG_DIR.mkdir(parents=True, exist_ok=True)
sys.path.append(str(BACKEND_DIR))

from ml.data import load_synthetic, synthetic_horizon, TARGET
from ml.features import FeatureConfig, build_features, feature_columns
from ml.splits import split_masks
from ml.train import FACTORIES, oof_scores, fit_calibrator
from ml.evaluate import best_f1_threshold, threshold_for_fa_rate
from ml.rules_eval import rules_scores

plt.rcParams.update({
    "font.family": "serif",
    "font.size": 10,
    "axes.titlesize": 11,
    "axes.labelsize": 10,
    "xtick.labelsize": 9,
    "ytick.labelsize": 9,
    "figure.autolayout": True
})

def generate_curves():
    df, failures = load_synthetic()
    horizon = synthetic_horizon()
    fcfg = FeatureConfig()
    feats = build_features(df, fcfg)
    drop = ["fiber_length_km", "n_obs"]
    cols = [c for c in feature_columns(feats) if c not in set(drop)]
    
    meta = df[["fiber_id", "timestamp", TARGET]]
    seed = 0
    tr, te, info = split_masks(meta, mode="fiber_time", test_frac=0.3, seed=seed, horizon_days=horizon)
    X, y, g = feats[cols].to_numpy(), df[TARGET].to_numpy(), df["fiber_id"].to_numpy()
    
    # 1. XGBoost
    f_xgb = FACTORIES["xgboost"]
    oof_xgb = oof_scores(f_xgb, X[tr], y[tr], g[tr], seed=seed)
    thr_xgb = best_f1_threshold(y[tr], oof_xgb)
    model_xgb = f_xgb(y[tr], seed=seed).fit(X[tr], y[tr])
    score_xgb = model_xgb.predict_proba(X[te])[:, 1]
    
    # 2. Random Forest
    f_rf = FACTORIES["random_forest"]
    oof_rf = oof_scores(f_rf, X[tr], y[tr], g[tr], seed=seed)
    thr_rf = best_f1_threshold(y[tr], oof_rf)
    model_rf = f_rf(y[tr], seed=seed).fit(X[tr], y[tr])
    score_rf = model_rf.predict_proba(X[te])[:, 1]
    
    # 3. Regras (Baseline)
    rules_df = rules_scores(df, horizon, fail_loss_db=3.0)
    score_rules = rules_df.loc[te, "rules_score"].to_numpy()
    alert_rules = rules_df.loc[te, "rules_alert"].to_numpy()
    
    y_test = y[te]
    
    # Curvas ROC
    fpr_xgb, tpr_xgb, _ = roc_curve(y_test, score_xgb)
    roc_auc_xgb = auc(fpr_xgb, tpr_xgb)
    
    fpr_rf, tpr_rf, _ = roc_curve(y_test, score_rf)
    roc_auc_rf = auc(fpr_rf, tpr_rf)
    
    fpr_rules, tpr_rules, _ = roc_curve(y_test, score_rules)
    roc_auc_rules = auc(fpr_rules, tpr_rules)
    
    # Curvas PR
    p_xgb, r_xgb, _ = precision_recall_curve(y_test, score_xgb)
    pr_auc_xgb = average_precision_score(y_test, score_xgb)
    
    p_rf, r_rf, _ = precision_recall_curve(y_test, score_rf)
    pr_auc_rf = average_precision_score(y_test, score_rf)
    
    p_rules, r_rules, _ = precision_recall_curve(y_test, score_rules)
    pr_auc_rules = average_precision_score(y_test, score_rules)
    
    # Matrizes de confusão
    pred_xgb = (score_xgb >= thr_xgb).astype(int)
    cm_xgb = confusion_matrix(y_test, pred_xgb)
    
    cm_rules = confusion_matrix(y_test, alert_rules)
    
    fig, axes = plt.subplots(2, 2, figsize=(11, 9), dpi=300)
    
    # Subplot A: Curva ROC
    ax = axes[0, 0]
    ax.plot(fpr_xgb, tpr_xgb, color="#2e75b6", lw=2, label=f"XGBoost (AUC = {roc_auc_xgb:.3f})")
    ax.plot(fpr_rf, tpr_rf, color="#1f4e79", lw=2, label=f"Random Forest (AUC = {roc_auc_rf:.3f})")
    ax.plot(fpr_rules, tpr_rules, color="#595959", lw=1.8, linestyle="--", label=f"Regras (AUC = {roc_auc_rules:.3f})")
    ax.plot([0, 1], [0, 1], color="#a6a6a6", lw=1, linestyle=":")
    ax.set_title("(a) Curva ROC (Receiver Operating Characteristic)", fontweight="bold")
    ax.set_xlabel("Taxa de Falsos Positivos (1 - Especificidade)")
    ax.set_ylabel("Taxa de Verdadeiros Positivos (Sensibilidade)")
    ax.legend(loc="lower right", framealpha=0.9)
    ax.grid(linestyle=":", alpha=0.5)
    
    # Subplot B: Curva Precision-Recall
    ax = axes[0, 1]
    ax.plot(r_xgb, p_xgb, color="#2e75b6", lw=2, label=f"XGBoost (AUC-PR = {pr_auc_xgb:.3f})")
    ax.plot(r_rf, p_rf, color="#1f4e79", lw=2, label=f"Random Forest (AUC-PR = {pr_auc_rf:.3f})")
    ax.plot(r_rules, p_rules, color="#595959", lw=1.8, linestyle="--", label=f"Regras (AUC-PR = {pr_auc_rules:.3f})")
    baseline_p = y_test.sum() / len(y_test)
    ax.axhline(y=baseline_p, color="#c00000", linestyle=":", label=f"Prevalência real ({baseline_p*100:.1f}%)")
    ax.set_title("(b) Curva Precision-Recall", fontweight="bold")
    ax.set_xlabel("Sensibilidade (Recall)")
    ax.set_ylabel("Precisão (Precision)")
    ax.legend(loc="upper right", framealpha=0.9)
    ax.grid(linestyle=":", alpha=0.5)
    
    # Subplot C: Matriz de Confusão XGBoost
    ax = axes[1, 0]
    cax1 = ax.matshow(cm_xgb, cmap="Blues", alpha=0.85)
    ax.set_title(f"(c) Matriz de Confusão: XGBoost (Limiar F1 = {thr_xgb:.3f})", fontweight="bold", pad=12)
    for i in range(2):
        for j in range(2):
            val = cm_xgb[i, j]
            color = "white" if val > cm_xgb.max()/2 else "black"
            ax.text(j, i, f"{val:,}".replace(",", "."), ha="center", va="center", color=color, fontweight="bold", fontsize=11)
    ax.set_xticks([0, 1])
    ax.set_yticks([0, 1])
    ax.set_xticklabels(["0 (Não Falha)", "1 (Falha <= 7d)"])
    ax.set_yticklabels(["0 (Não Falha)", "1 (Falha <= 7d)"])
    ax.set_xlabel("Previsão do Modelo")
    ax.set_ylabel("Classe Real Observada")
    
    # Subplot D: Matriz de Confusão Regras
    ax = axes[1, 1]
    cax2 = ax.matshow(cm_rules, cmap="Blues", alpha=0.85)
    ax.set_title("(d) Matriz de Confusão: Baseline por Regras", fontweight="bold", pad=12)
    for i in range(2):
        for j in range(2):
            val = cm_rules[i, j]
            color = "white" if val > cm_rules.max()/2 else "black"
            ax.text(j, i, f"{val:,}".replace(",", "."), ha="center", va="center", color=color, fontweight="bold", fontsize=11)
    ax.set_xticks([0, 1])
    ax.set_yticks([0, 1])
    ax.set_xticklabels(["0 (Não Falha)", "1 (Falha <= 7d)"])
    ax.set_yticklabels(["0 (Não Falha)", "1 (Falha <= 7d)"])
    ax.set_xlabel("Classificação das Regras")
    ax.set_ylabel("Classe Real Observada")
    
    fig.tight_layout()
    out_png = FIG_DIR / "figura_3_9_curvas_avaliacao_matriz_confusao.png"
    out_svg = FIG_DIR / "figura_3_9_curvas_avaliacao_matriz_confusao.svg"
    fig.savefig(out_png, dpi=300, bbox_inches="tight")
    fig.savefig(out_svg, bbox_inches="tight")
    plt.close(fig)
    print(f"Salvo: {out_png} e {out_svg}")

if __name__ == "__main__":
    generate_curves()

