"""
Comparação PAREADA entre modelos, divisão a divisão (a partir de backend/):

    python -m ml.compare --split fiber
    python -m ml.compare --split fiber_time --a xgboost@FA_regras --b rules

Nota: as divisões partilham fibras entre si (não são independentes), por isso o intervalo de confiança
é indicativo; as vitórias por divisão são a leitura mais robusta.
"""
from __future__ import annotations

import argparse

import numpy as np
import pandas as pd

from .data import ARTIFACTS_DIR

METRICS = ["recall", "precision", "f1", "auc_pr", "detect_rate", "lead_median_days",
           "fa_fiber_rate", "fa_per_1000_rows"]
LOWER_IS_BETTER = {"fa_fiber_rate", "fa_per_1000_rows", "brier", "ece"}


def paired(res: pd.DataFrame, a: str, b: str, metric: str, n_boot: int = 2000, seed: int = 0):
    p = res.pivot_table(index="seed", columns="model", values=metric)
    if a not in p or b not in p:
        return None
    d = (p[a] - p[b]).dropna().to_numpy()
    if len(d) == 0:
        return None
    rng = np.random.default_rng(seed)
    boots = rng.choice(d, size=(n_boot, len(d)), replace=True).mean(axis=1)
    lo, hi = np.percentile(boots, [2.5, 97.5])
    wins = int((d < 0).sum() if metric in LOWER_IS_BETTER else (d > 0).sum())
    return {"metric": metric, "A": p[a].mean(), "B": p[b].mean(), "diff": d.mean(),
            "ic95_lo": lo, "ic95_hi": hi, "A_melhor_em": f"{wins}/{len(d)}"}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--split", default="fiber")
    ap.add_argument("--a", nargs="+", default=["xgboost", "random_forest", "xgboost@FA_regras", "random_forest@FA_regras"])
    ap.add_argument("--b", default="rules")
    args = ap.parse_args()
    res = pd.read_csv(ARTIFACTS_DIR / f"results_{args.split}.csv")
    out = []
    for a in args.a:
        rows = [r for m in METRICS if (r := paired(res, a, args.b, m))]
        if not rows:
            continue
        t = pd.DataFrame(rows).round(3)
        block = f"\n### {a} contra {args.b} (split={args.split}; menor é melhor em fa_*)\n\n" + t.to_string(index=False)
        print(block)
        out.append(block)
    (ARTIFACTS_DIR / f"comparison_{args.split}.txt").write_text("\n".join(out), encoding="utf-8")


if __name__ == "__main__":
    main()
