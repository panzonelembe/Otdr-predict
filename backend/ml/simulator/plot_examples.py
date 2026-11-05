"""Gera um gráfico com uma fibra de cada cenário (para verificar e para a tese).
Uso: python -m ml.simulator.plot_examples
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

root = Path(__file__).resolve().parents[3]
df = pd.read_csv(root / "data" / "synthetic" / "synthetic_measurements.csv", parse_dates=["timestamp"])
order = ["healthy", "stable_event", "tapping", "degrade_repaired",
         "bend_to_failure", "dirty_connector_to_failure", "bad_splice_to_failure", "sudden_cut"]

fig, axes = plt.subplots(4, 2, figsize=(13, 11), sharex=False)
for ax, sc in zip(axes.ravel(), order):
    cand = df[df.gt_scenario == sc]
    with_fail = cand[cand.gt_is_failure_row == 1].fiber_id.unique()
    if len(with_fail):                      # nos cenários de falha, mostrar fibras que falham dentro da janela
        cand = cand[cand.fiber_id.isin(with_fail)]
    fid = cand.groupby("fiber_id").size().sort_values().index[-1]   # a de série mais longa
    f = df[df.fiber_id == fid]
    delta = f.total_loss_db - f.total_loss_db.iloc[:10].median()
    ax.plot(f.timestamp, delta.clip(upper=8), lw=1.1, label="perda total (relativa)")
    pos = f[f.failure_within_h == 1]
    if len(pos):
        ax.scatter(pos.timestamp, delta.loc[pos.index].clip(upper=8), s=10, c="red", label=f"janela de {7} dias antes da falha")
    ax.set_title(f"{sc}  ({fid})", fontsize=10)
    ax.set_ylabel("dB")
    ax.grid(alpha=.3)
axes[0, 0].legend(fontsize=8)
fig.suptitle("Exemplos do dataset sintético — DADOS SIMULADOS", fontweight="bold")
fig.tight_layout()
out = root / "data" / "synthetic" / "exemplos_cenarios.png"
fig.savefig(out, dpi=110)
print("gravado em", out)
