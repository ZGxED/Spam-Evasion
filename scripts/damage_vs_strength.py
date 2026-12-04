"""Day 3: how much does each attack hurt the BASE models as its strength grows? (seed 42)

    python scripts/damage_vs_strength.py

-> results/damage_vs_strength.csv   (model, attack, strength, spam recall, ASR, accuracy)
-> results/damage_vs_strength.png   (paper figure: spam recall vs strength, one panel per attack)
Strength 0 = clean test set. The dotted line marks the frozen main-table strength.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from src import attacks
from src.config import A1_STRENGTHS, A2_STRENGTHS, A3_STRENGTHS, MAIN, MODEL_NAMES, PRIMARY_SEED
from src.data import load_sms, top_ham_tokens, top_spam_words
from src.metrics import attack_success_rate, classification_metrics
from src.models import make_model
from src.run_grid import attack_test_set

seed = PRIMARY_SEED
X_tr, X_te, y_tr, y_te = load_sms(seed)
spam_w, ham_t = top_spam_words(X_tr, y_tr), top_ham_tokens(X_tr, y_tr)
SWEEPS = {"a1": A1_STRENGTHS, "a2": A2_STRENGTHS, "a3": A3_STRENGTHS}

rows = []
for name in MODEL_NAMES:
    model = make_model(name, seed=seed).fit(X_tr, y_tr)
    pred_clean = model.predict(X_te)
    clean = classification_metrics(y_te, pred_clean)
    for atk, strengths in SWEEPS.items():
        rows.append({"model": name, "attack": atk, "strength": 0, "recall": clean["recall"],
                     "asr": 0.0, "accuracy": clean["accuracy"]})
        for s in strengths:
            fn = {"a1": lambda t: attacks.obfuscate(t, s, seed, spam_w),
                  "a2": lambda t: attacks.add_good_words(t, s, seed, ham_t),
                  "a3": lambda t: attacks.synonym_swap(t, s, model)}[atk]
            pred = model.predict(attack_test_set(X_te, y_te, fn))
            m = classification_metrics(y_te, pred)
            rows.append({"model": name, "attack": atk, "strength": s, "recall": m["recall"],
                         "asr": attack_success_rate(y_te, pred_clean, pred),
                         "accuracy": m["accuracy"]})
df = pd.DataFrame(rows)
df.to_csv(ROOT / "results" / "damage_vs_strength.csv", index=False)
print(df.pivot_table(index=["attack", "strength"], columns="model", values="recall").round(3).to_string())

# ---- figure ----------------------------------------------------------------
# Categorical slots 1-3 of the validated reference palette (CVD-safe; contrast WARN on white,
# so every line also has a direct label and its own marker shape).
STYLE = {"nb": ("#257de0", "o", "Naive Bayes"), "lr": ("#f47230", "s", "Logistic Reg."),
         "svm": ("#00b894", "^", "Linear SVM")}
TITLES = {"a1": "A1 obfuscation\n(share of target words changed)",
          "a2": "A2 good-word insertion\n(ham words appended)",
          "a3": "A3 synonym swap\n(max swaps per message)"}
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.size": 10, "axes.edgecolor": INK2, "axes.labelcolor": INK,
                     "xtick.color": INK2, "ytick.color": INK2, "text.color": INK})

fig, axes = plt.subplots(1, 3, figsize=(11, 3.8), sharey=True)
for ax, atk in zip(axes, SWEEPS):
    d = df[df.attack == atk]
    for name in MODEL_NAMES:
        color, marker, label = STYLE[name]
        dm = d[d.model == name].sort_values("strength")
        ax.plot(dm.strength, dm.recall, color=color, lw=2, marker=marker, ms=7,
                markeredgecolor="white", markeredgewidth=1.5, label=label, zorder=3)
    # direct labels at the line ends, nudged apart so they never collide
    ends = sorted(((d[(d.model == n)].sort_values("strength").recall.iloc[-1], n)
                   for n in MODEL_NAMES))
    placed = []
    for y, n in ends:
        y_lab = max(y, placed[-1] + 0.07) if placed else y
        placed.append(y_lab)
        ax.annotate(STYLE[n][2], (d.strength.max(), y), xytext=(8, (y_lab - y) * 180),
                    textcoords="offset points", va="center", fontsize=8.5, color=INK)
    ax.axvline(MAIN[atk], color=INK2, lw=1, ls=":", zorder=1)
    ax.text(MAIN[atk], 1.02, "main", ha="center", va="bottom", fontsize=8, color=INK2,
            transform=ax.get_xaxis_transform())
    ax.set_title(TITLES[atk], fontsize=10, pad=14)
    ax.set_xticks([0] + SWEEPS[atk])
    ax.set_xlim(-0.04 * max(SWEEPS[atk]), max(SWEEPS[atk]) * 1.45)
    ax.set_ylim(0, 1.0)
    ax.grid(axis="y", color=GRID, lw=0.8, zorder=0)
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_xlabel("attack strength (0 = clean)", color=INK2)
axes[0].set_ylabel("spam recall (seed 42)")
axes[0].legend(loc="lower left", frameon=False, fontsize=8.5)
fig.suptitle("Damage vs attack strength on the base models", fontsize=12, x=0.01, ha="left")
fig.tight_layout()
fig.savefig(ROOT / "results" / "damage_vs_strength.png", dpi=200)
print("wrote results/damage_vs_strength.{csv,png}")
