"""Day 2 checkpoint (DETAILED_PLAN.md Day 2): do the attacks hurt, and do they stay readable?

    python scripts/attack_checkpoint.py

1. 10 attacked spam per attack, side by side with the original (main strengths, seed 42,
   A3 against Naive Bayes) -> results/attack_samples_seed42.csv. Read them: same message? still spam?
2. Spam recall of every base model, clean vs each attack -> results/attack_checkpoint_seed42.csv.
   Gate: Naive Bayes recall must drop by at least 10 points under at least one attack.
3. A3 cost (model queries and swaps per message) -> results/a3_queries_seed42.csv
"""
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import pandas as pd

from src import attacks
from src.config import MAIN, MODEL_NAMES, PRIMARY_SEED
from src.data import load_sms, top_ham_tokens, top_spam_words
from src.metrics import attack_success_rate, classification_metrics
from src.models import make_model, spam_score
from src.run_grid import attack_fns, attack_test_set

seed = PRIMARY_SEED
X_tr, X_te, y_tr, y_te = load_sms(seed)
spam_t, ham_t = top_spam_words(X_tr, y_tr), top_ham_tokens(X_tr, y_tr)  # A1 targets, A2 pool
OUT = ROOT / "results"

# ---- 2. damage per model --------------------------------------------------
rows, nb, q_rows = [], None, []
for name in MODEL_NAMES:
    model = make_model(name, seed=seed).fit(X_tr, y_tr)
    nb = model if name == "nb" else nb
    pred_clean = model.predict(X_te)
    rows.append({"model": name, "condition": "clean", **classification_metrics(y_te, pred_clean),
                 "asr": None})
    stats = {}
    fns = attack_fns(seed, spam_t, ham_t, model)
    fns["a3"] = lambda t, m=model: attacks.synonym_swap(t, MAIN["a3"], m, stats=stats)
    for cond, fn in fns.items():
        pred = model.predict(attack_test_set(X_te, y_te, fn))
        rows.append({"model": name, "condition": cond, **classification_metrics(y_te, pred),
                     "asr": attack_success_rate(y_te, pred_clean, pred)})
    print(f"{name}: A3 used {stats['queries'] / stats['messages']:.0f} queries and "
          f"{stats['swaps'] / stats['messages']:.2f} swaps per message")
    q_rows.append({"model": name, "queries_per_message": stats["queries"] / stats["messages"],
                   "swaps_per_message": stats["swaps"] / stats["messages"]})
pd.DataFrame(q_rows).to_csv(OUT / f"a3_queries_seed{seed}.csv", index=False)
damage = pd.DataFrame(rows)
damage.to_csv(OUT / f"attack_checkpoint_seed{seed}.csv", index=False)
print("\nspam recall (rows: model, columns: condition)")
print(damage.pivot(index="model", columns="condition", values="recall")
      .reindex(columns=["clean", "a1", "a2", "a3", "combined"]).round(3).to_string())
nbr = damage[damage.model == "nb"].set_index("condition")["recall"]
drop = 100 * (nbr["clean"] - nbr.drop("clean").min())
print(f"\nGATE: largest NB recall drop = {drop:.1f} points -> {'PASS' if drop >= 10 else 'FAIL'}")

# ---- 1. samples for the readability check --------------------------------
spam = [t for t, y in zip(X_te, y_te) if y == 1]
picked = random.Random(seed).sample(spam, 10)
fns = attack_fns(seed, spam_t, ham_t, nb)
samples = []
for cond in ["a1", "a2", "a3", "combined"]:
    attacked = fns[cond](picked)
    before, after = spam_score(nb, picked), spam_score(nb, attacked)
    for o, a, b, s in zip(picked, attacked, before, after):
        samples.append({"attack": cond, "original": o, "attacked": a,
                        "nb_score_before": round(float(b), 2), "nb_score_after": round(float(s), 2)})
pd.DataFrame(samples).to_csv(OUT / f"attack_samples_seed{seed}.csv", index=False)
for cond in ["a1", "a2", "a3"]:
    print(f"\n--- {cond} (3 of 10, full list in attack_samples_seed{seed}.csv) ---")
    for r in [r for r in samples if r["attack"] == cond][:3]:
        print(f"  BEFORE ({r['nb_score_before']:+.1f}): {r['original'][:150]}")
        print(f"  AFTER  ({r['nb_score_after']:+.1f}): {r['attacked'][:150]}\n")
