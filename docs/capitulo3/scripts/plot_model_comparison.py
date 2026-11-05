#!/usr/bin/env python3
"""
Gera os gráficos de comparação empírica de desempenho entre modelos de Machine Learning
e a baseline por regras (Figura 3.7):
- Modalidades de partição: Divisão por Fibra vs. Divisão Temporal por Fibra e Data (fiber_time)
- Métricas: Precisão, Recall, F1, Taxa de Deteção, Antecedência Mediana e Falsos Alarmes.
"""
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

PROJECT_ROOT = Path(__file__).resolve().parents[3]
ARTIFACTS_DIR = PROJECT_ROOT / "backend" / "ml" / "artifacts"
FIG_DIR = PROJECT_ROOT / "docs" / "capitulo3" / "figuras"
FIG_DIR.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    "font.family": "serif",
    "font.size": 10,
    "axes.titlesize": 11,
    "axes.labelsize": 10,
    "xtick.labelsize": 9,
    "ytick.labelsize": 9,
    "legend.fontsize": 8.5,
    "figure.titlesize": 12,
    "figure.autolayout": True
})

def plot_comparison():
    rf = pd.read_csv(ARTIFACTS_DIR / "results_fiber.csv")
    rft = pd.read_csv(ARTIFACTS_DIR / "results_fiber_time.csv")
    
    # Ordem dos métodos para apresentação
    methods = [
        ("rules", "Regras (Baseline)", "#595959"),
        ("random_forest", "Random Forest (F1 máx.)", "#1f4e79"),
        ("xgboost", "XGBoost (F1 máx.)", "#2e75b6"),
        ("random_forest@FA_regras", "RF @ FA Regras", "#70ad47"),
        ("xgboost@FA_regras", "XGB @ FA Regras", "#ed7d31")
    ]
    
    m_keys = [m[0] for m in methods]
    m_labels = [m[1] for m in methods]
    m_colors = [m[2] for m in methods]
    
    # Agrupamento e médias (20 divisões)
    rf_mean = rf.groupby("model").mean(numeric_only=True).reindex(m_keys)
    rft_mean = rft.groupby("model").mean(numeric_only=True).reindex(m_keys)
    rf_std = rf.groupby("model").std(numeric_only=True).reindex(m_keys)
    rft_std = rft.groupby("model").std(numeric_only=True).reindex(m_keys)

    fig, axes = plt.subplots(2, 3, figsize=(14, 8.5), dpi=300)
    
    # Métricas a plotar em cada subplot
    configs = [
        ("f1", "F1-Score (Equilíbrio P/R)", "(a)", (0, 0.7)),
        ("precision", "Precisão (Precision)", "(b)", (0, 0.95)),
        ("recall", "Sensibilidade (Recall)", "(c)", (0, 0.85)),
        ("detect_rate", "Taxa de Deteção de Falhas", "(d)", (0, 0.95)),
        ("lead_median_days", "Antecedência Mediana (dias)", "(e)", (0, 16)),
        ("fa_per_1000_rows", "Falsos Alarmes / 1.000 Registos", "(f)", (0, 11))
    ]
    
    x = np.arange(len(methods))
    width = 0.36
    
    for idx, (col, title, tag, ylim) in enumerate(configs):
        ax = axes[idx // 3, idx % 3]
        
        y_fiber = rf_mean[col].values
        err_fiber = rf_std[col].values
        
        y_time = rft_mean[col].values
        err_time = rft_std[col].values
        
        rects1 = ax.bar(x - width/2, y_fiber, width, label="Partição por Fibra (fiber)",
                        color="#1f4e79", edgecolor="black", yerr=err_fiber, capsize=3, alpha=0.9)
        rects2 = ax.bar(x + width/2, y_time, width, label="Partição Temporal + Embargo (fiber_time)",
                        color="#c55a11", edgecolor="black", yerr=err_time, capsize=3, alpha=0.9)
        
        ax.set_title(f"{tag} {title}", fontweight="bold", pad=6)
        ax.set_xticks(x)
        ax.set_xticklabels(m_labels, rotation=32, ha="right", fontsize=8)
        ax.set_ylim(ylim)
        ax.grid(axis="y", linestyle="--", alpha=0.5)
        
        # Adicionar valores numéricos sobre as barras
        for r in rects1:
            h = r.get_height()
            fmt = f"{h:.2f}" if ylim[1] < 5 else f"{h:.1f}"
            ax.annotate(fmt, xy=(r.get_x() + r.get_width()/2, h),
                        xytext=(0, 3), textcoords="offset points", ha="center", va="bottom", fontsize=7)
        for r in rects2:
            h = r.get_height()
            fmt = f"{h:.2f}" if ylim[1] < 5 else f"{h:.1f}"
            ax.annotate(fmt, xy=(r.get_x() + r.get_width()/2, h),
                        xytext=(0, 3), textcoords="offset points", ha="center", va="bottom", fontsize=7)
        
        if idx == 0:
            ax.legend(loc="upper right", framealpha=0.9, fontsize=8)

    fig.tight_layout()
    out_png = FIG_DIR / "figura_3_7_comparacao_metricas_modelos.png"
    out_svg = FIG_DIR / "figura_3_7_comparacao_metricas_modelos.svg"
    fig.savefig(out_png, dpi=300, bbox_inches="tight")
    fig.savefig(out_svg, bbox_inches="tight")
    plt.close(fig)
    print(f"Salvo: {out_png} e {out_svg}")

if __name__ == "__main__":
    plot_comparison()

