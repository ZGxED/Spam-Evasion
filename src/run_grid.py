"""Fill the experiment grid for ONE seed -> results/grid_seed{S}.csv  (P5).

    python -m src.run_grid --seed 42          # one seed
    python -m src.run_grid --all              # all 5 seeds
    python -m src.run_grid --seed 42 --dedup  # duplicate messages removed -> grid_seed42_dedup.csv

Also saves every cell's test predictions to results/preds/preds_seed{S}.npz (for McNemar).

Cells whose attack/defense is not implemented yet are skipped and logged, so this runs
from Day 1 (base x clean) and fills in as teammates merge their work.
"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from . import attacks, defenses
from .config import (AUGMENT_SEED_OFFSET, CONDITIONS, CONFIGS, MAIN, MODEL_NAMES, PRIMARY_SEED,
                     SEEDS)
from .data import load_sms, top_ham_tokens, top_spam_words
from .metrics import attack_success_rate, classification_metrics
from .models import make_model

RESULTS = Path(__file__).resolve().parent.parent / "results"


def attack_fns(seed, spam_targets, ham_tokens, model):
    """condition -> callable(list[str]) -> list[str]. Attacks see only spam texts."""
    a1 = lambda t: attacks.obfuscate(t, MAIN["a1"], seed, spam_targets)
    a2 = lambda t: attacks.add_good_words(t, MAIN["a2"], seed, ham_tokens)
    a3 = lambda t: attacks.synonym_swap(t, MAIN["a3"], model)  # finds its own targets (attackSpec.md)
    return {"a1": a1, "a2": a2, "a3": a3, "combined": lambda t: a2(a3(a1(t)))}


def attack_test_set(X_test, y_test, fn):
    """Attack spam only; ham untouched."""
    idx = [i for i, y in enumerate(y_test) if y == 1]
    attacked = fn([X_test[i] for i in idx])
    out = list(X_test)
    for i, t in zip(idx, attacked):
        out[i] = t
    return out


def d2_attacks(name, seed, X_tr, y_tr, spam_w, ham_t, which=("a1", "a2", "a3")):
    """Single-text callables that make the D2 training copies. A3 copies are made against a model
    of the same type trained on CLEAN TRAINING data only. `which` selects the attacks
    (leave-one-attack-out uses two of the three)."""
    aug_seed = seed + AUGMENT_SEED_OFFSET
    fns = {"a1": lambda t: attacks.obfuscate([t], MAIN["a1"], aug_seed, spam_w)[0],
           "a2": lambda t: attacks.add_good_words([t], MAIN["a2"], aug_seed, ham_t)[0]}
    if "a3" in which:
        surrogate = make_model(name, seed=seed).fit(X_tr, y_tr)
        fns["a3"] = lambda t: attacks.synonym_swap([t], MAIN["a3"], surrogate)[0]
    return [fns[a] for a in which]


def fit_config(name, cfg, seed, X_tr, y_tr, spam_w, ham_t, vocab, d2_which=("a1", "a2", "a3")):
    """Train one model in one configuration (base, d1, d2, d1d2)."""
    norm = defenses.make_normalizer(vocab) if cfg in ("d1", "d1d2") else None
    Xfit, yfit = X_tr, y_tr
    if cfg in ("d2", "d1d2"):
        aug = d2_attacks(name, seed, X_tr, y_tr, spam_w, ham_t, d2_which)
        Xfit, yfit = defenses.augment_train(X_tr, y_tr, aug, seed + AUGMENT_SEED_OFFSET)
    return make_model(name, normalizer=norm, seed=seed).fit(Xfit, yfit)


def run(seed, dedup=False):
    X_tr, X_te, y_tr, y_te = load_sms(seed, dedup=dedup)
    spam_w = top_spam_words(X_tr, y_tr)    # A1 targets
    ham_t = top_ham_tokens(X_tr, y_tr)     # A2 pool
    vocab = defenses.training_vocab(X_tr)  # D1 known words
    rows, preds = [], {}
    for name in MODEL_NAMES:
        for cfg in CONFIGS:
            try:
                model = fit_config(name, cfg, seed, X_tr, y_tr, spam_w, ham_t, vocab)
            except NotImplementedError as e:
                print(f"skip {name}/{cfg}: {e}")
                continue
            pred_clean = model.predict(X_te)
            fns = attack_fns(seed, spam_w, ham_t, model)
            for cond in CONDITIONS:
                try:
                    if cond == "clean":
                        pred, asr = pred_clean, None
                    else:
                        pred = model.predict(attack_test_set(X_te, y_te, fns[cond]))
                        asr = attack_success_rate(y_te, pred_clean, pred)
                except NotImplementedError as e:
                    print(f"skip {name}/{cfg}/{cond}: {e}")
                    continue
                rows.append({"seed": seed, "model": name, "config": cfg, "condition": cond,
                             **classification_metrics(y_te, pred), "asr": asr})
                preds[f"{name}|{cfg}|{cond}"] = np.asarray(pred, dtype=np.int8)
    df = pd.DataFrame(rows)
    tag = f"seed{seed}" + ("_dedup" if dedup else "")
    (RESULTS / "preds").mkdir(parents=True, exist_ok=True)
    out = RESULTS / f"grid_{tag}.csv"
    df.to_csv(out, index=False)
    np.savez_compressed(RESULTS / "preds" / f"preds_{tag}.npz", y_true=np.asarray(y_te), **preds)
    print(f"wrote {out} ({len(df)} cells)")
    return df


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=PRIMARY_SEED)
    ap.add_argument("--all", action="store_true", help="run all seeds in config.SEEDS")
    ap.add_argument("--dedup", action="store_true", help="drop duplicate messages before splitting")
    a = ap.parse_args()
    for s in (SEEDS if a.all else [a.seed]):
        run(s, dedup=a.dedup)
