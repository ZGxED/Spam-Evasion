"""Fill the experiment grid for ONE seed -> results/grid_seed{S}.csv  (P5).

    python -m src.run_grid --seed 42

Cells whose attack/defense is not implemented yet are skipped and logged, so this runs
from Day 1 (base x clean) and fills in as teammates merge their work.
"""
import argparse
from pathlib import Path

import pandas as pd

from . import attacks, defenses
from .config import AUGMENT_SEED_OFFSET, CONDITIONS, CONFIGS, MAIN, MODEL_NAMES, PRIMARY_SEED
from .data import load_sms, top_ham_tokens, top_spam_tokens, top_spam_words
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


def run(seed):
    X_tr, X_te, y_tr, y_te = load_sms(seed)
    spam_t = top_spam_tokens(X_tr, y_tr)   # D1 vocabulary (TODO P4: use the full training vocab)
    spam_w = top_spam_words(X_tr, y_tr)    # A1 targets
    ham_t = top_ham_tokens(X_tr, y_tr)
    aug_seed = seed + AUGMENT_SEED_OFFSET
    rows = []
    for name in MODEL_NAMES:
        for cfg in CONFIGS:
            try:
                norm = None
                if cfg in ("d1", "d1d2"):
                    norm = defenses.make_normalizer(set(spam_t) | set(ham_t))
                Xfit, yfit = X_tr, y_tr
                if cfg in ("d2", "d1d2"):
                    # A3 copies are made against a model trained on CLEAN TRAIN data only.
                    # TODO(P4): leave-one-attack-out variant.
                    surrogate = make_model(name, seed=seed).fit(X_tr, y_tr)
                    aug = [lambda t: attacks.obfuscate([t], MAIN["a1"], aug_seed, spam_w)[0],
                           lambda t: attacks.add_good_words([t], MAIN["a2"], aug_seed, ham_t)[0],
                           lambda t, m=surrogate: attacks.synonym_swap([t], MAIN["a3"], m)[0]]
                    Xfit, yfit = defenses.augment_train(X_tr, y_tr, aug, aug_seed)
                model = make_model(name, normalizer=norm, seed=seed).fit(Xfit, yfit)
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
    df = pd.DataFrame(rows)
    RESULTS.mkdir(exist_ok=True)
    out = RESULTS / f"grid_seed{seed}.csv"
    df.to_csv(out, index=False)
    print(f"wrote {out} ({len(df)} cells)")
    return df


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=PRIMARY_SEED)
    run(ap.parse_args().seed)
