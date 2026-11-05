#!/usr/bin/env python3
"""
Gera o gráfico de importância das características (features) para o modelo XGBoost (Figura 3.8).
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
    "figure.autolayout": True
})

def plot_importance():
    imp = pd.read_csv(ARTIFACTS_DIR / "importance_xgboost.csv")
    # Colunas: Unnamed: 0 (nome) e importance
    feat_col = imp.columns[0]
    val_col = imp.columns[1]
    
    imp = imp.sort_values(by=val_col, ascending=True) # Ascendente para barh
    
    # Dicionário de tradução/explicação das variáveis
    feat_desc = {
        "ev_now": "Perda atual do evento (ev_now)",
        "ev_minus_ref": "Diferença p/ perda ref. (ev_minus_ref)",
        "ev_med": "Mediana perda últimas 3 med. (ev_med)",
        "pulse_ns": "Largura do pulso OTDR (pulse_ns)",
        "tl_minus_ref": "Perda total p/ ref. (tl_minus_ref)",
        "ev_range_14D": "Amplitude perda janela 14d (ev_range_14D)",
        "ev_range_7D": "Amplitude perda janela 7d (ev_range_7D)",
        "refl_now": "Reflectância atual (refl_now)",
        "ev_std_14D": "Desvio padrão perda 14d (ev_std_14D)",
        "ev_slope_14D": "Inclinação perda 14d (ev_slope_14D)",
        "days_in_event": "Dias contínuos com evento (days_in_event)",
        "ev_std_7D": "Desvio padrão perda 7d (ev_std_7D)",
        "tl_slope_14D": "Inclinação perda total 14d (tl_slope_14D)",
        "n_events_minus_ref": "N.º eventos p/ ref. (n_events_minus_ref)",
        "refl_minus_ref": "Reflectância p/ ref. (refl_minus_ref)",
        "snr_db": "Relação sinal-ruído (snr_db)",
        "pos_shift_m": "Variação na posição evento (pos_shift_m)",
        "ev_slope_7D": "Inclinação perda 7d (ev_slope_7D)",
        "n_pts_14D": "N.º medições janela 14d (n_pts_14D)",
        "ev_diff1": "Variação diária perda (ev_diff1)",
        "n_pts_7D": "N.º medições janela 7d (n_pts_7D)",
        "type_bending_event": "Tipo: Curvatura (type_bending_event)",
        "gap_days": "Intervalo desde última med. (gap_days)",
        "type_bad_splice": "Tipo: Má emenda (type_bad_splice)",
        "pulse_changed": "Alteração de pulso (pulse_changed)",
        "refl_missing": "Reflectância ausente (refl_missing)",
        "type_dirty_connector": "Tipo: Conector sujo (type_dirty_connector)",
        "type_fiber_tapping": "Tipo: Escuta óptica (type_fiber_tapping)",
        "type_fiber_cut": "Tipo: Corte de fibra (type_fiber_cut)"
    }
    
    labels = [feat_desc.get(f, f) for f in imp[feat_col]]
    vals = imp[val_col].values
    
    fig, ax = plt.subplots(figsize=(9.5, 8.5), dpi=300)
    
    colors = ["#c00000" if v > 0.10 else "#1f4e79" if v > 0.02 else "#595959" for v in vals]
    bars = ax.barh(range(len(labels)), vals, color=colors, edgecolor="black", height=0.68)
    
    ax.set_yticks(range(len(labels)))
    ax.set_yticklabels(labels, fontsize=8.5)
    ax.set_xlabel("Importância relativa (Gain / Gini ponderado)", fontweight="bold")
    ax.set_title("Importância das Características no Modelo Final XGBoost (N = 29 atributos)",
                 fontweight="bold", pad=10)
    ax.grid(axis="x", linestyle="--", alpha=0.5)
    
    for bar in bars:
        w = bar.get_width()
        if w > 0.001:
            ax.text(w + 0.003, bar.get_y() + bar.get_height()/2, f"{w:.3f} ({w*100:.1f}%)",
                    va="center", ha="left", fontsize=7.5)
        else:
            ax.text(w + 0.002, bar.get_y() + bar.get_height()/2, "0,000",
                    va="center", ha="left", fontsize=7.5, color="#7f7f7f")
            
    ax.set_xlim(0, 0.32)
    
    fig.tight_layout()
    out_png = FIG_DIR / "figura_3_8_importancia_caracteristicas_xgboost.png"
    out_svg = FIG_DIR / "figura_3_8_importancia_caracteristicas_xgboost.svg"
    fig.savefig(out_png, dpi=300, bbox_inches="tight")
    fig.savefig(out_svg, bbox_inches="tight")
    plt.close(fig)
    print(f"Salvo: {out_png} e {out_svg}")

if __name__ == "__main__":
    plot_importance()

