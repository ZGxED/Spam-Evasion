"""Day 5 statistics over the 5 seeds (P5). Needs `python -m src.run_grid --all` first.

    python scripts/stats_ci.py

-> results/summary_ci.csv        mean and 95% CI half-width (t = 2.776, df = 4) of every metric,
                                 per model x config x condition
-> results/clean_cost_ci.csv     clean accuracy of each defended config minus base, per seed, with CI
-> results/mcnemar.csv           exact McNemar test, base vs each defended config, every seed:
                                 attacked conditions on the test SPAM (the messages the attacker
                                 changed), clean condition on the whole test set
-> results/mcnemar_summary.csv   per comparison: seed-42 p, Holm-adjusted seed-42 p (family = all
                                 45 seed-42 comparisons), and in how many of the 5 seeds p < 0.05
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import numpy as np
import pandas as pd
from statsmodels.stats.multitest import multipletests

from src.config import CONDITIONS, MODEL_NAMES, PRIMARY_SEED, SEEDS
from src.metrics import ci95, mcnemar_pvalue

R = ROOT / "results"
grid = pd.concat([pd.read_csv(R / f"grid_seed{s}.csv") for s in SEEDS], ignore_index=True)
assert grid.groupby(["model", "config", "condition"]).seed.nunique().eq(len(SEEDS)).all(), \
    "every cell must exist for every seed: run `python -m src.run_grid --all`"

# ---- summary with CIs -------------------------------------------------------
rows = []
for (m, c, cond), g in grid.groupby(["model", "config", "condition"], sort=False):
    row = {"model": m, "config": c, "condition": cond, "n_seeds": len(g)}
    for metric in ("accuracy", "precision", "recall", "f1", "asr"):
        v = g[metric].dropna()
        if len(v):
            row[f"{metric}_mean"], row[f"{metric}_ci"] = ci95(v)
    rows.append(row)
summary = pd.DataFrame(rows)
summary.to_csv(R / "summary_ci.csv", index=False)

# ---- clean cost ---------------------------------------------------------------
clean = grid[grid.condition == "clean"].pivot_table(index=["seed", "model"], columns="config",
                                                     values="accuracy")
rows = []
for m in MODEL_NAMES:
    for c in ("d1", "d2", "d1d2"):
        diff = (clean.xs(m, level="model")[c] - clean.xs(m, level="model")["base"]).values
        mean, ci = ci95(diff)
        rows.append({"model": m, "config": c, "clean_cost_mean": mean, "clean_cost_ci": ci,
                     "worst_seed": diff.min(), "within_2_points": bool(mean > -0.02)})
cost = pd.DataFrame(rows)
cost.to_csv(R / "clean_cost_ci.csv", index=False)

# ---- McNemar --------------------------------------------------------------------
rows = []
for s in SEEDS:
    P = np.load(R / "preds" / f"preds_seed{s}.npz")
    y = P["y_true"]
    spam = y == 1
    for m in MODEL_NAMES:
        for c in ("d1", "d2", "d1d2"):
            for cond in CONDITIONS:
                base, d = P[f"{m}|base|{cond}"], P[f"{m}|{c}|{cond}"]
                mask = np.ones_like(y, bool) if cond == "clean" else spam
                yb, pb, pd_ = y[mask], base[mask], d[mask]
                rb, rd = pb == yb, pd_ == yb
                rows.append({"seed": s, "model": m, "config": c, "condition": cond,
                             "n": int(mask.sum()), "base_right_def_wrong": int((rb & ~rd).sum()),
                             "base_wrong_def_right": int((~rb & rd).sum()),
                             "p": mcnemar_pvalue(yb, pb, pd_)})
mc = pd.DataFrame(rows)
mc.to_csv(R / "mcnemar.csv", index=False)

s42 = mc[mc.seed == PRIMARY_SEED].copy()
s42["p_holm"] = multipletests(s42.p, method="holm")[1]
agg = mc.groupby(["model", "config", "condition"], sort=False).agg(
    seeds_p_lt_005=("p", lambda p: int((p < 0.05).sum())),
    defended_better_seeds=("base_wrong_def_right", "size"))
better = mc.assign(better=mc.base_wrong_def_right > mc.base_right_def_wrong).groupby(
    ["model", "config", "condition"], sort=False).better.sum()
agg["defended_better_seeds"] = better
msum = s42.set_index(["model", "config", "condition"])[
    ["base_right_def_wrong", "base_wrong_def_right", "p", "p_holm"]].join(agg).reset_index()
msum = msum.rename(columns={"p": "p_seed42", "p_holm": "p_seed42_holm"})
msum.to_csv(R / "mcnemar_summary.csv", index=False)

# ---- print --------------------------------------------------------------------
fmt = lambda r: f"{r.recall_mean:.3f}±{r.recall_ci:.3f}"
summary["recall"] = summary.apply(fmt, axis=1)
print("Spam recall, mean ± 95% CI over 5 seeds")
print(summary.pivot_table(index=["model", "config"], columns="condition", values="recall",
                          aggfunc="first")[CONDITIONS].to_string())
print("\nClean cost (accuracy points)")
print(cost.assign(clean_cost=lambda d: (100 * d.clean_cost_mean).round(2).astype(str) + " ± "
                  + (100 * d.clean_cost_ci).round(2).astype(str))[["model", "config", "clean_cost"]]
      .to_string(index=False))
print("\nMcNemar, D1+D2 vs base")
print(msum[msum.config == "d1d2"][["model", "condition", "base_right_def_wrong",
      "base_wrong_def_right", "p_seed42", "p_seed42_holm", "seeds_p_lt_005"]].to_string(index=False))
