"""Paper figures (P5, model owners use theirs). Needs the grids (`python -m src.run_grid --all`)
and `python scripts/stats_ci.py` first.

    python scripts/figures.py

-> results/class_distribution.png   template Figure 2: class counts in the training set
-> results/cm_{nb,lr,svm}.png        confusion matrices: base/clean, base/combined attack,
                                     D1+D2/combined attack (seed 42; template Figure 1 = first panel)
-> results/roc_pr.png                template Figure 3: ROC and precision-recall, base models,
                                     clean (solid) vs combined attack (dashed), seed 42
-> results/before_after.png          spam recall per condition and defense, mean ± 95% CI, 5 seeds
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.metrics import (average_precision_score, confusion_matrix, precision_recall_curve,
                             roc_auc_score, roc_curve)

from src.config import CONDITIONS, MODEL_NAMES, PRIMARY_SEED
from src.data import load_sms, top_ham_tokens, top_spam_words
from src.models import make_model, spam_score
from src.run_grid import attack_fns, attack_test_set

R = ROOT / "results"
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
# Validated categorical slots (reference palette 1-4). Contrast WARN on white -> legends,
# direct labels / markers, and the CSVs as table view.
C4 = ["#257de0", "#f47230", "#00b894", "#f2a600"]
NAMES = {"nb": "Naive Bayes", "lr": "Logistic Regression", "svm": "Linear SVM"}
plt.rcParams.update({"font.size": 10, "axes.edgecolor": INK2, "axes.labelcolor": INK,
                     "xtick.color": INK2, "ytick.color": INK2, "text.color": INK})


def tidy(ax, grid_axis="y"):
    ax.spines[["top", "right"]].set_visible(False)
    if grid_axis:
        ax.grid(axis=grid_axis, color=GRID, lw=0.8, zorder=0)
        ax.set_axisbelow(True)


seed = PRIMARY_SEED
X_tr, X_te, y_tr, y_te = load_sms(seed)

# ---- Figure 2: class distribution ------------------------------------------------
counts = pd.Series(y_tr).map({0: "Ham", 1: "Spam"}).value_counts()[["Ham", "Spam"]]
fig, ax = plt.subplots(figsize=(4, 3.2))
bars = ax.bar(counts.index, counts.values, color=C4[0], width=0.55, edgecolor="white", lw=2, zorder=3)
for b, v in zip(bars, counts.values):
    ax.text(b.get_x() + b.get_width() / 2, v, f"{v:,} ({v / counts.sum():.1%})", ha="center",
            va="bottom", fontsize=9, color=INK)
ax.set_ylabel("messages")
ax.set_title(f"Training set class distribution (n = {counts.sum():,})", fontsize=10, loc="left")
tidy(ax)
fig.tight_layout()
fig.savefig(R / "class_distribution.png", dpi=200)
plt.close(fig)

# ---- confusion matrices ------------------------------------------------------------
P = np.load(R / "preds" / f"preds_seed{seed}.npz")
panels = [("base", "clean", "Base, clean"), ("base", "combined", "Base, combined attack"),
          ("d1d2", "combined", "D1+D2, combined attack")]
for m in MODEL_NAMES:
    fig, axes = plt.subplots(1, 3, figsize=(10, 3.2))
    for ax, (cfg, cond, title) in zip(axes, panels):
        cm = confusion_matrix(P["y_true"], P[f"{m}|{cfg}|{cond}"], labels=[0, 1])
        sns.heatmap(cm, annot=True, fmt="d", cmap="Blues", cbar=False, ax=ax, vmin=0,
                    vmax=len(P["y_true"]), xticklabels=["Ham", "Spam"], yticklabels=["Ham", "Spam"],
                    linewidths=2, linecolor="white", annot_kws={"fontsize": 11})
        ax.set_title(title, fontsize=10)
        ax.set_xlabel("Predicted")
        ax.set_ylabel("True" if ax is axes[0] else "")
    fig.suptitle(f"{NAMES[m]}: confusion matrices (seed {seed})", fontsize=11, x=0.01, ha="left")
    fig.tight_layout()
    fig.savefig(R / f"cm_{m}.png", dpi=200)
    plt.close(fig)

# ---- ROC / PR ----------------------------------------------------------------------
spam_w, ham_t = top_spam_words(X_tr, y_tr), top_ham_tokens(X_tr, y_tr)
fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 4.2))
markers = {"nb": "o", "lr": "s", "svm": "^"}
for i, m in enumerate(MODEL_NAMES):
    model = make_model(m, seed=seed).fit(X_tr, y_tr)
    X_adv = attack_test_set(X_te, y_te, attack_fns(seed, spam_w, ham_t, model)["combined"])
    for X, ls, tag in ((X_te, "-", "clean"), (X_adv, "--", "attacked")):
        s = spam_score(model, X)
        fpr, tpr, _ = roc_curve(y_te, s)
        prec, rec, _ = precision_recall_curve(y_te, s)
        a1.plot(fpr, tpr, color=C4[i], lw=2, ls=ls,
                label=f"{m.upper()}, {tag}: AUC {roc_auc_score(y_te, s):.3f}")
        a2.plot(rec, prec, color=C4[i], lw=2, ls=ls, drawstyle="steps-post",
                label=f"{m.upper()}, {tag}: AP {average_precision_score(y_te, s):.3f}")
a1.plot([0, 1], [0, 1], color=INK2, lw=1, ls=":")
a1.set_title("ROC (AUC in legend)", fontsize=10, loc="left")
a1.set_xlabel("false positive rate (ham flagged)")
a1.set_ylabel("true positive rate (spam caught)")
a2.set_title("Precision-recall (AP in legend)", fontsize=10, loc="left")
a2.set_xlabel("recall")
a2.set_ylabel("precision")
for ax in (a1, a2):
    tidy(ax, "both")
    ax.legend(fontsize=8, frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.17), ncol=2)
fig.suptitle(f"Base models, clean (solid) vs combined attack (dashed), seed {seed}",
             fontsize=11, x=0.01, ha="left")
fig.set_size_inches(11, 5.2)
fig.subplots_adjust(left=0.07, right=0.98, top=0.85, bottom=0.27, wspace=0.22)
fig.savefig(R / "roc_pr.png", dpi=200)
plt.close(fig)

# ---- before / after ------------------------------------------------------------------
S = pd.read_csv(R / "summary_ci.csv")
CFG = [("base", "No defense"), ("d1", "D1 normalization"), ("d2", "D2 adversarial training"),
       ("d1d2", "D1 + D2")]
COND = {"clean": "Clean", "a1": "A1", "a2": "A2", "a3": "A3", "combined": "Comb."}
fig, axes = plt.subplots(1, 3, figsize=(13, 4.2), sharey=True)
w = 0.2
for ax, m in zip(axes, MODEL_NAMES):
    x = np.arange(len(CONDITIONS))
    for j, (cfg, label) in enumerate(CFG):
        d = S[(S.model == m) & (S.config == cfg)].set_index("condition").loc[CONDITIONS]
        ax.bar(x + (j - 1.5) * w, d.recall_mean, w, yerr=d.recall_ci, color=C4[j], label=label,
               edgecolor="white", lw=1, zorder=3,
               error_kw={"ecolor": INK2, "elinewidth": 1, "capsize": 2})
    ax.set_xticks(x, [COND[c] for c in CONDITIONS], fontsize=8.5)
    ax.set_ylim(0, 1.05)
    ax.set_title(NAMES[m], fontsize=10)
    tidy(ax)
axes[0].set_ylabel("spam recall (mean ± 95% CI, 5 seeds)")
handles, labels = axes[0].get_legend_handles_labels()
fig.legend(handles, labels, loc="upper left", bbox_to_anchor=(0.01, 0.95), ncol=4, frameon=False,
           fontsize=9)
fig.suptitle("Spam recall before and after the defenses "
             "(A1 obfuscation, A2 good words, A3 synonyms, Comb. = all three)",
             fontsize=11, x=0.01, ha="left")
fig.tight_layout(rect=(0, 0, 1, 0.9))
fig.savefig(R / "before_after.png", dpi=200)
plt.close(fig)
print("wrote class_distribution.png, cm_{nb,lr,svm}.png, roc_pr.png, before_after.png")
