#!/usr/bin/env python3
"""
Gera os gráficos de distribuição real do projeto OTDR Predict:
1. Figura 3.2: Distribuição das fibras por cenário de simulação e medições por tipo de evento.
2. Figura 3.3: Histogramas e densidades das principais variáveis físicas operacionais.
"""
from pathlib import Path
import json
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

PROJECT_ROOT = Path(__file__).resolve().parents[3]
DATA_DIR = PROJECT_ROOT / "data" / "synthetic"
FIG_DIR = PROJECT_ROOT / "docs" / "capitulo3" / "figuras"
FIG_DIR.mkdir(parents=True, exist_ok=True)

# Configurações de estilo acadêmico
plt.rcParams.update({
    "font.family": "serif",
    "font.size": 10,
    "axes.titlesize": 11,
    "axes.labelsize": 10,
    "xtick.labelsize": 9,
    "ytick.labelsize": 9,
    "legend.fontsize": 9,
    "figure.titlesize": 12,
    "figure.autolayout": True
})

def plot_scenarios_and_events():
    with open(DATA_DIR / "synthetic_meta.json", "r", encoding="utf-8") as f:
        meta = json.load(f)
    df = pd.read_csv(DATA_DIR / "synthetic_measurements.csv")
    
    scenarios = meta["scenario_counts"]
    # Ordenar por contagem decrescente
    sc_sorted = sorted(scenarios.items(), key=lambda x: x[1], reverse=True)
    sc_labels = [s[0] for s in sc_sorted]
    sc_vals = [s[1] for s in sc_sorted]
    
    # Mapeamento para nomes legíveis em português
    sc_names = {
        "healthy": "Saudável (healthy)",
        "stable_event": "Evento estável (stable_event)",
        "degrade_repaired": "Degradação reparada (degrade_repaired)",
        "bend_to_failure": "Curvatura até à falha (bend_to_failure)",
        "bad_splice_to_failure": "Má emenda até à falha (bad_splice)",
        "dirty_connector_to_failure": "Conector sujo até à falha (dirty_conn)",
        "sudden_cut": "Corte súbito (sudden_cut)",
        "tapping": "Escuta óptica (tapping)"
    }
    sc_pt = [sc_names.get(k, k) for k in sc_labels]
    
    ev_counts = df["event_type"].value_counts()
    ev_labels = ev_counts.index.tolist()
    ev_vals = ev_counts.values.tolist()
    ev_names = {
        "normal": "Normal (sem anomalia)",
        "dirty_connector": "Conector sujo (dirty_connector)",
        "bad_splice": "Má emenda (bad_splice)",
        "bending_event": "Curvatura (bending_event)",
        "fiber_tapping": "Escuta (fiber_tapping)",
        "fiber_cut": "Corte físico (fiber_cut)"
    }
    ev_pt = [ev_names.get(k, k) for k in ev_labels]

    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.8), dpi=300)
    
    # Gráfico A: Fibras por cenário (Total = 200 fibras)
    bars1 = axes[0].barh(range(len(sc_pt)), sc_vals, color="#1f4e79", edgecolor="#0d233a", height=0.65)
    axes[0].set_yticks(range(len(sc_pt)))
    axes[0].set_yticklabels(sc_pt)
    axes[0].invert_yaxis()
    axes[0].set_xlabel("Número de fibras simuladas (N = 200)")
    axes[0].set_title("(a) Distribuição de Fibras por Cenário", fontweight="bold", pad=8)
    axes[0].grid(axis="x", linestyle="--", alpha=0.5)
    for bar in bars1:
        w = bar.get_width()
        axes[0].text(w + 1.2, bar.get_y() + bar.get_height()/2, f"{int(w)} ({w/200*100:.1f}%)",
                     va="center", ha="left", fontsize=8.5)
    axes[0].set_xlim(0, 82)
    
    # Gráfico B: Medições por tipo de evento (Total = 31.012 medições)
    bars2 = axes[1].barh(range(len(ev_pt)), ev_vals, color="#2e75b6", edgecolor="#143c61", height=0.65)
    axes[1].set_yticks(range(len(ev_pt)))
    axes[1].set_yticklabels(ev_pt)
    axes[1].invert_yaxis()
    axes[1].set_xlabel("Número de registos / medições (N = 31.012)")
    axes[1].set_title("(b) Distribuição de Medições por Tipo de Evento", fontweight="bold", pad=8)
    axes[1].grid(axis="x", linestyle="--", alpha=0.5)
    total_m = len(df)
    for bar in bars2:
        w = bar.get_width()
        axes[1].text(w + 400, bar.get_y() + bar.get_height()/2, f"{int(w):,} ({w/total_m*100:.1f}%)".replace(",", "."),
                     va="center", ha="left", fontsize=8.5)
    axes[1].set_xlim(0, 26500)
    
    fig.tight_layout()
    out_png = FIG_DIR / "figura_3_2_distribuicao_cenarios_eventos.png"
    out_svg = FIG_DIR / "figura_3_2_distribuicao_cenarios_eventos.svg"
    fig.savefig(out_png, dpi=300, bbox_inches="tight")
    fig.savefig(out_svg, bbox_inches="tight")
    plt.close(fig)
    print(f"Salvo: {out_png} e {out_svg}")

def plot_physical_variables():
    df = pd.read_csv(DATA_DIR / "synthetic_measurements.csv")
    
    fig, axes = plt.subplots(2, 2, figsize=(10.5, 7.5), dpi=300)
    axes = axes.flatten()
    
    # 1. Perda Máxima do Evento (dB)
    ax = axes[0]
    ev_loss = df["max_event_loss_db"].dropna()
    ax.hist(ev_loss, bins=45, color="#1f4e79", edgecolor="white", alpha=0.85, density=False)
    ax.axvline(x=0.30, color="#d9534f", linestyle="--", linewidth=1.5, label="Limiar anômalo (0,30 dB)")
    ax.axvline(x=3.00, color="#c00000", linestyle="-", linewidth=2.0, label="Limiar de falha (3,00 dB)")
    ax.set_title("(a) Perda Máxima do Evento (max_event_loss_db)", fontweight="bold")
    ax.set_xlabel("Perda individual do evento (dB)")
    ax.set_ylabel("Frequência absoluta")
    ax.legend(loc="upper right", framealpha=0.9)
    ax.grid(linestyle=":", alpha=0.5)
    
    # 2. Perda Total do Enlace (dB)
    ax = axes[1]
    tl = df["total_loss_db"].dropna()
    ax.hist(tl, bins=45, color="#2e75b6", edgecolor="white", alpha=0.85)
    ax.set_title("(b) Perda Total do Enlace (total_loss_db)", fontweight="bold")
    ax.set_xlabel("Atenuação acumulada total (dB)")
    ax.set_ylabel("Frequência absoluta")
    ax.grid(linestyle=":", alpha=0.5)
    
    # 3. Relação Sinal-Ruído (SNR em dB)
    ax = axes[2]
    snr = df["snr_db"].dropna()
    ax.hist(snr, bins=40, color="#595959", edgecolor="white", alpha=0.85)
    ax.set_title("(c) Relação Sinal-Ruído (snr_db)", fontweight="bold")
    ax.set_xlabel("Qualidade de sinal SNR (dB)")
    ax.set_ylabel("Frequência absoluta")
    ax.grid(linestyle=":", alpha=0.5)
    
    # 4. Comprimento e Posição dos Eventos
    ax = axes[3]
    lengths = df.groupby("fiber_id")["fiber_length_km"].first()
    ax.hist(lengths, bins=25, color="#385723", edgecolor="white", alpha=0.85)
    ax.set_title("(d) Comprimento das Fibras no Enlace (fiber_length_km)", fontweight="bold")
    ax.set_xlabel("Comprimento da fibra óptica (km)")
    ax.set_ylabel("Número de fibras (N = 200)")
    ax.grid(linestyle=":", alpha=0.5)
    
    fig.tight_layout()
    out_png = FIG_DIR / "figura_3_3_distribuicao_variaveis_fisicas.png"
    out_svg = FIG_DIR / "figura_3_3_distribuicao_variaveis_fisicas.svg"
    fig.savefig(out_png, dpi=300, bbox_inches="tight")
    fig.savefig(out_svg, bbox_inches="tight")
    plt.close(fig)
    print(f"Salvo: {out_png} e {out_svg}")

if __name__ == "__main__":
    plot_scenarios_and_events()
    plot_physical_variables()

