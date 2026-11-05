#!/usr/bin/env python3
"""
Gera os diagramas estruturais e conceituais do Capítulo III (Metodologia):
- Figura 3.1: Fases do desenvolvimento da metodologia (Diagrama de blocos de fases).
- Figura 3.4: Pipeline de pré-processamento e engenharia de características causais.
- Figura 3.5: Esquema da partição agrupada por fibra com divisão temporal e embargo.
- Figura 3.6: Arquitetura do sistema inteligente OTDR Predict e fluxo de dados.
"""
from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.patches as patches

PROJECT_ROOT = Path(__file__).resolve().parents[3]
FIG_DIR = PROJECT_ROOT / "docs" / "capitulo3" / "figuras"
FIG_DIR.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    "font.family": "serif",
    "font.size": 10
})

def draw_box(ax, x, y, w, h, text, title=None, facecolor="#eaf2f8", edgecolor="#1f4e79", lw=1.5, text_color="#0d233a"):
    box = patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.03",
                                 facecolor=facecolor, edgecolor=edgecolor, linewidth=lw)
    ax.add_patch(box)
    if title:
        ax.text(x + w/2, y + h - 0.15, title, ha="center", va="top",
                fontweight="bold", fontsize=9.5, color=text_color)
        ax.text(x + w/2, y + (h - 0.2)/2, text, ha="center", va="center",
                fontsize=8, color=text_color)
    else:
        ax.text(x + w/2, y + h/2, text, ha="center", va="center",
                fontsize=8.5, color=text_color, fontweight="medium")

def draw_arrow(ax, x1, y1, x2, y2, color="#1f4e79", lw=1.5):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="-|>", color=color, lw=lw, mutation_scale=14))

def generate_figura_3_1():
    """Fases metodológicas do projeto."""
    fig, ax = plt.subplots(figsize=(11, 4.2), dpi=300)
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 4)
    ax.axis("off")
    
    phases = [
        ("Fase 1", "Modelação Física e\nSimulação OTDR\n(200 fibras, 180 dias)"),
        ("Fase 2", "Engenharia de Features\nCausais e Rotulagem\n(H = 7 dias)"),
        ("Fase 3", "Divisão Estruturada\n(por fibra e tempo)\ne Embargo"),
        ("Fase 4", "Treino, Calibração e\nValidação Pareada\n(RF, XGB vs. Regras)"),
        ("Fase 5", "Implementação de\nAPI (FastAPI) e\nInterface (Next.js)")
    ]
    
    w, h = 1.75, 2.4
    y = 0.8
    for i, (fase, desc) in enumerate(phases):
        x = 0.4 + i * 2.15
        color = "#d9e1f2" if i % 2 == 0 else "#e2efda"
        edge = "#1f4e79" if i % 2 == 0 else "#385723"
        txt_c = "#0d233a" if i % 2 == 0 else "#1e4620"
        draw_box(ax, x, y, w, h, desc, title=fase, facecolor=color, edgecolor=edge, text_color=txt_c)
        if i < len(phases) - 1:
            draw_arrow(ax, x + w, y + h/2, x + w + 0.38, y + h/2, color="#595959", lw=2)
            
    fig.tight_layout()
    fig.savefig(FIG_DIR / "figura_3_1_fases_metodologia.png", dpi=300, bbox_inches="tight")
    fig.savefig(FIG_DIR / "figura_3_1_fases_metodologia.svg", bbox_inches="tight")
    plt.close(fig)

def generate_figura_3_4():
    """Pipeline de pré-processamento e características causais."""
    fig, ax = plt.subplots(figsize=(12, 6.5), dpi=300)
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 7)
    ax.axis("off")
    
    # Camada 1: Entrada
    draw_box(ax, 0.5, 5.2, 3.0, 1.3, "Medições OTDR Brutas (31.012 linhas)\n16 atributos (temporais e ópticos)\nOrdenação por (fiber_id, timestamp)",
             title="1. Entrada de Dados", facecolor="#f2f2f2", edgecolor="#595959")
    
    # Camada 2: Filtragem
    draw_box(ax, 4.5, 5.2, 3.2, 1.3, "Exclusão das medições pós-falha\n(gt_is_failure_row == 1 descartadas)\nRemoção de 56 linhas na falha\nBase líquida: 30.956 linhas",
             title="2. Higienização & Descarte", facecolor="#fee9d6", edgecolor="#c55a11")
    
    # Camada 3: Imputação & Referência Causal
    draw_box(ax, 8.5, 5.2, 3.0, 1.3, "Preenchimento de max_reflectance_db (-90 dB)\nCálculo causal da perda de referência:\nmediana expansiva das primeiras 10 med.",
             title="3. Tratamento Causal", facecolor="#e2efda", edgecolor="#385723")
             
    draw_arrow(ax, 3.5, 5.85, 4.45, 5.85)
    draw_arrow(ax, 7.7, 5.85, 8.45, 5.85)
    draw_arrow(ax, 10.0, 5.2, 10.0, 4.4)
    
    # Camada 4: Engenharia de Atributos
    draw_box(ax, 7.5, 2.5, 4.0, 1.8, "Janelas temporais móveis ('7D' e '14D'):\n• Inclinações lineares (ev_slope, tl_slope)\n• Dispersões móveis (std, range, n_pts)\n• Variações incrementais (ev_diff1, pos_shift)\n• Indicadores one-hot dos 5 tipos de anomalia\n• Contagem de persistência (days_in_event)",
             title="4. Engenharia de 29 Features", facecolor="#d9e1f2", edgecolor="#1f4e79")
             
    # Camada 5: Remoção de vazamento
    draw_box(ax, 2.5, 2.7, 4.0, 1.4, "Exclusão estrita de preditores proibidos:\n• fiber_id, timestamp (chaves temporais)\n• wavelength_nm (constante a 1650 nm)\n• colunas gt_* (alvos e etiquetas ground truth)\n• fiber_length_km e n_obs (atalhos)",
             title="5. Prevenção de Vazamento", facecolor="#fce4d6", edgecolor="#c00000")
             
    draw_arrow(ax, 7.5, 3.4, 6.55, 3.4)
    draw_arrow(ax, 2.5, 3.4, 1.5, 3.4)
    
    # Camada 6: Saída
    draw_box(ax, 0.5, 0.5, 11.0, 1.2, "Matriz de Características Alinhada: X in R^(30.956 x 29) e Vetor de Rótulos y in {0, 1}^(30.956)\nTaxa de positivos no conjunto limpo: 391 / 30.956 = 1,26% (desbalanceamento de ~1 : 78)",
             title="6. Conjunto de Dados Estruturado para Modelação", facecolor="#eaf2f8", edgecolor="#1f4e79")
             
    draw_arrow(ax, 1.5, 2.7, 1.5, 1.75)
    
    fig.tight_layout()
    fig.savefig(FIG_DIR / "figura_3_4_pipeline_preprocessamento.png", dpi=300, bbox_inches="tight")
    fig.savefig(FIG_DIR / "figura_3_4_pipeline_preprocessamento.svg", bbox_inches="tight")
    plt.close(fig)

def generate_figura_3_5():
    """Esquema de divisão treino/teste e embargo temporal."""
    fig, ax = plt.subplots(figsize=(11, 5.2), dpi=300)
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 5.5)
    ax.axis("off")
    
    # Título do gráfico
    ax.text(5.5, 5.2, "Esquema da Partição Agrupada por Fibra e Temporal (fiber_time)",
            ha="center", va="top", fontweight="bold", fontsize=11, color="#0d233a")
            
    # Linha temporal
    ax.plot([1.0, 10.0], [3.2, 3.2], color="#595959", lw=2, zorder=1)
    ax.scatter([1.0, 6.0, 6.8, 10.0], [3.2, 3.2, 3.2, 3.2], color="#1f4e79", s=50, zorder=2)
    
    ax.text(1.0, 3.45, "Início do Estudo\n(2026-01-01)", ha="center", va="bottom", fontsize=8)
    ax.text(6.0, 3.45, "Corte - H dias\n(Corte do Treino)", ha="center", va="bottom", fontsize=8, color="#1f4e79", fontweight="bold")
    ax.text(6.8, 3.45, "Corte Temporal (Q=0,6)\n(Início do Teste)", ha="center", va="bottom", fontsize=8, color="#c55a11", fontweight="bold")
    ax.text(10.0, 3.45, "Fim da Janela\n(2026-06-29)", ha="center", va="bottom", fontsize=8)
    
    # Barra de Treino
    p_tr = patches.Rectangle((1.0, 2.3), 5.0, 0.6, facecolor="#d9e1f2", edgecolor="#1f4e79", lw=1.5)
    ax.add_patch(p_tr)
    ax.text(3.5, 2.6, "Conjunto de Treino (Datas <= Corte - H)\n140 Fibras de Treino (70% do total)",
            ha="center", va="center", fontsize=8.5, fontweight="bold", color="#1f4e79")
            
    # Barra de Embargo
    p_emb = patches.Rectangle((6.0, 2.3), 0.8, 0.6, facecolor="#fce4d6", edgecolor="#c00000", lw=1.5, hatch="//")
    ax.add_patch(p_emb)
    ax.text(6.4, 2.6, "Embargo\n(H = 7 dias)", ha="center", va="center", fontsize=7.5, fontweight="bold", color="#c00000")
    
    # Barra de Teste
    p_te = patches.Rectangle((6.8, 2.3), 3.2, 0.6, facecolor="#fee9d6", edgecolor="#c55a11", lw=1.5)
    ax.add_patch(p_te)
    ax.text(8.4, 2.6, "Conjunto de Teste (Datas >= Corte)\n60 Fibras de Teste (30% do total)",
            ha="center", va="center", fontsize=8.5, fontweight="bold", color="#c55a11")
            
    # Explicação das restrições
    draw_box(ax, 0.8, 0.3, 9.4, 1.4,
             "Garantias Metodológicas e Prevenção de Fuga de Informação (Data Leakage):\n"
             "1. Agrupamento por Fibra: Nenhuma das 60 fibras do conjunto de teste surge no conjunto de treino (assert train_fibers & test_fibers == vazio).\n"
             "2. Embargo Temporal: O intervalo de H=7 dias que antecede o corte é descartado do treino para impedir que os rótulos preditivos olhem para a janela de teste.\n"
             "3. Validação Cruzada OOF: No treino, é aplicado StratifiedGroupKFold (k=4 dobras) para calibrar probabilidades e definir limiares ótimos sem tocar no teste.",
             title="Isolamento Rigoroso entre Treino e Teste", facecolor="#f2f2f2", edgecolor="#595959")

    fig.tight_layout()
    fig.savefig(FIG_DIR / "figura_3_5_divisao_treino_teste_embargo.png", dpi=300, bbox_inches="tight")
    fig.savefig(FIG_DIR / "figura_3_5_divisao_treino_teste_embargo.svg", bbox_inches="tight")
    plt.close(fig)

def generate_figura_3_6():
    """Arquitetura do sistema inteligente OTDR Predict."""
    fig, ax = plt.subplots(figsize=(12, 7.5), dpi=300)
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 8.5)
    ax.axis("off")
    
    # Subgrafo Offline (Esquerda)
    box_offline = patches.FancyBboxPatch((0.4, 0.4), 4.2, 7.6, boxstyle="round,pad=0.03",
                                        facecolor="#f9fafb", edgecolor="#7f7f7f", linestyle="--", lw=1.2)
    ax.add_patch(box_offline)
    ax.text(2.5, 7.7, "Ambiente Offline: Preparação e Modelação", ha="center", va="center",
            fontweight="bold", fontsize=10, color="#1f4e79")
            
    draw_box(ax, 0.7, 6.3, 3.6, 0.9, "Simulador Físico OTDR\nParâmetros ópticos e 8 cenários",
             title="Gerador Sintético", facecolor="#eaf2f8", edgecolor="#1f4e79")
             
    draw_box(ax, 0.7, 4.9, 3.6, 0.9, "CSV Sintético (31.012 linhas)\nMetadata JSON & SQLite Local",
             title="Dados Persistidos", facecolor="#eaf2f8", edgecolor="#1f4e79")
             
    draw_box(ax, 0.7, 3.3, 3.6, 1.1, "Features Causais & Splits\nTreino com RF e XGBoost\nCalibração Isotónica OOF",
             title="Pipeline de Treino ML", facecolor="#d9e1f2", edgecolor="#1f4e79")
             
    draw_box(ax, 0.7, 0.8, 3.6, 1.9, "Artefactos de Modelação:\n• model_xgboost.joblib\n• model_xgboost.json\n• importance_xgboost.csv\n• results_fiber_time.csv",
             title="Repositório de Artefactos", facecolor="#fee9d6", edgecolor="#c55a11")
             
    draw_arrow(ax, 2.5, 6.3, 2.5, 5.85)
    draw_arrow(ax, 2.5, 4.9, 2.5, 4.45)
    draw_arrow(ax, 2.5, 3.3, 2.5, 2.75)
    
    # Subgrafo Runtime (Direita)
    box_runtime = patches.FancyBboxPatch((5.0, 0.4), 6.6, 7.6, boxstyle="round,pad=0.03",
                                       facecolor="#ffffff", edgecolor="#1f4e79", lw=1.5)
    ax.add_patch(box_runtime)
    ax.text(8.3, 7.7, "Ambiente Runtime: Sistema em Execução Local", ha="center", va="center",
            fontweight="bold", fontsize=10, color="#1f4e79")
            
    # Conexão de dados do offline para o runtime
    draw_arrow(ax, 4.3, 5.35, 5.35, 5.35, color="#1f4e79", lw=1.8)
    draw_arrow(ax, 4.3, 1.8, 5.35, 1.8, color="#c55a11", lw=1.8)
    
    draw_box(ax, 5.4, 4.9, 2.6, 1.0, "Base SQLite local\n(otdr.sqlite reconstruída\nse CSV for atualizado)",
             title="Camada de Dados", facecolor="#eaf2f8", edgecolor="#1f4e79")
             
    draw_box(ax, 5.4, 2.9, 2.6, 1.5, "Motor de Risco:\n• Baseline por Regras\n(Padrão no sistema)\n• Servidor ML (XGBoost)\n(Fallback automático p/ regras)",
             title="Módulo de Avaliação", facecolor="#e2efda", edgecolor="#385723")
             
    draw_box(ax, 5.4, 0.8, 2.6, 1.5, "FastAPI (Uvicorn :8000)\nEndpoints REST JSON:\n/health, /meta, /fibers,\n/risk, /alerts, /measurements",
             title="API de Serviços", facecolor="#d9e1f2", edgecolor="#1f4e79")
             
    draw_box(ax, 8.7, 1.8, 2.6, 3.5, "Frontend Web Next.js 16\n(React 19, TypeScript, Tailwind)\n• Dashboard Executivo\n• Inventário de Fibras\n• Gráfico Histórico OTDR\n• Centro de Alertas\n• Painel de Metodologia\n(Consumo via Hooks SWR)",
             title="Interface do Utilizador", facecolor="#fce4d6", edgecolor="#c00000")
             
    draw_arrow(ax, 6.7, 4.9, 6.7, 4.45)
    draw_arrow(ax, 6.7, 2.9, 6.7, 2.35)
    draw_arrow(ax, 8.0, 1.6, 8.65, 2.2, color="#1f4e79", lw=1.8)
    draw_arrow(ax, 8.65, 3.5, 8.05, 1.8, color="#595959", lw=1.2) # Resposta HTTP
    
    fig.tight_layout()
    fig.savefig(FIG_DIR / "figura_3_6_arquitetura_sistema.png", dpi=300, bbox_inches="tight")
    fig.savefig(FIG_DIR / "figura_3_6_arquitetura_sistema.svg", bbox_inches="tight")
    plt.close(fig)

if __name__ == "__main__":
    generate_figura_3_1()
    generate_figura_3_4()
    generate_figura_3_5()
    generate_figura_3_6()
    print("Todos os diagramas gerados com sucesso.")
