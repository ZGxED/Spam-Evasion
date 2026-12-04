"""Day 4 extra experiments on seed 42 (P4 and P3).

    python scripts/extra_experiments.py

1. Leave-one-attack-out (LOAO): train D2 on two attacks, test on the third (the one it never saw).
   Compared with the base model and with full D2 (trained on all three).
   -> results/loao_seed42.csv
2. A1 per trick: each obfuscation trick alone at strength 1.0, base model vs D1.
   -> results/a1_tricks_seed42.csv
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import pandas as pd

from src import attacks, defenses
from src.config import MAIN, MODEL_NAMES, PRIMARY_SEED
from src.data import load_sms, top_ham_tokens, top_spam_words
from src.metrics import attack_success_rate, classification_metrics
from src.run_grid import attack_fns, attack_test_set, fit_config

seed = PRIMARY_SEED
X_tr, X_te, y_tr, y_te = load_sms(seed)
spam_w, ham_t = top_spam_words(X_tr, y_tr), top_ham_tokens(X_tr, y_tr)
vocab = defenses.training_vocab(X_tr)
OUT = ROOT / "results"
ATTACKS = ["a1", "a2", "a3"]


def evaluate(model, cond):
    pred_clean = model.predict(X_te)
    if cond == "clean":
        return pred_clean, classification_metrics(y_te, pred_clean), None
    fn = attack_fns(seed, spam_w, ham_t, model)[cond]
    pred = model.predict(attack_test_set(X_te, y_te, fn))
    return pred, classification_metrics(y_te, pred), attack_success_rate(y_te, pred_clean, pred)


# ---- 1. leave-one-attack-out ----------------------------------------------
rows = []
for name in MODEL_NAMES:
    base = fit_config(name, "base", seed, X_tr, y_tr, spam_w, ham_t, vocab)
    full = fit_config(name, "d2", seed, X_tr, y_tr, spam_w, ham_t, vocab)
    for held in ATTACKS:
        trained_on = tuple(a for a in ATTACKS if a != held)
        loao = fit_config(name, "d2", seed, X_tr, y_tr, spam_w, ham_t, vocab, d2_which=trained_on)
        for variant, model in [("base", base), (f"d2_without_{held}", loao), ("d2_all", full)]:
            for cond in ("clean", held):
                _, m, asr = evaluate(model, cond)
                rows.append({"model": name, "held_out": held, "trained_on": "+".join(trained_on),
                             "variant": variant.replace(f"_without_{held}", "_loao"),
                             "condition": cond, **m, "asr": asr})
    print(f"LOAO {name} done")
loao = pd.DataFrame(rows)
loao.to_csv(OUT / f"loao_seed{seed}.csv", index=False)
print("\nLOAO: spam recall on the HELD-OUT attack")
print(loao[loao.condition != "clean"].pivot_table(index=["model", "held_out"], columns="variant",
      values="recall")[["base", "d2_loao", "d2_all"]].round(3).to_string())

# ---- 2. A1 per trick --------------------------------------------------------
rows = []
for name in MODEL_NAMES:
    for cfg in ("base", "d1"):
        model = fit_config(name, cfg, seed, X_tr, y_tr, spam_w, ham_t, vocab)
        pred_clean = model.predict(X_te)
        for trick in attacks.A1_TRICKS:
            fn = lambda t, tr=trick: attacks.obfuscate(t, 1.0, seed, spam_w, trick=tr)
            pred = model.predict(attack_test_set(X_te, y_te, fn))
            rows.append({"model": name, "config": cfg, "trick": trick, "strength": 1.0,
                         **classification_metrics(y_te, pred),
                         "asr": attack_success_rate(y_te, pred_clean, pred)})
tricks = pd.DataFrame(rows)
tricks.to_csv(OUT / f"a1_tricks_seed{seed}.csv", index=False)
print("\nA1 per trick (strength 1.0): spam recall")
print(tricks.pivot_table(index=["model", "config"], columns="trick", values="recall").round(3).to_string())
