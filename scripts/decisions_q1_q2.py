"""Evidence for open decisions Q1 and Q2 (see notes.md). Clean data only, no attacks.

    python scripts/decisions_q1_q2.py

Q1: does the professor's "strip punctuation" step change the clean baselines?
    Compares the current pipeline with two readings of "strip punctuation"
    (delete the characters, or replace them with a space), on all 5 seeds.
    -> results/decision_q1_strip_punct.csv
Q2: class_weight / C for LR and SVM, alpha for NB, chosen by 5-fold CV on the
    TRAINING set of seed 42 only (the test set is never touched).
    -> results/decision_q2_cv.csv

Historical record: the committed CSVs were produced on 4 Dec, BEFORE Q1/Q2 were applied to
src/models.py. Since then the base pipeline strips punctuation by space, so "current" and
"strip_space" are the same thing, and the outputs of a re-run may differ slightly.
"""
import re
import string
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import pandas as pd
from sklearn.model_selection import GridSearchCV, StratifiedKFold

from src.config import SEEDS
from src.data import load_sms
from src.metrics import classification_metrics
from src.models import make_model

_PUNCT = re.compile(f"[{re.escape(string.punctuation)}]")


class StripPunct:
    """Picklable normalizer. mode='delete': cl@im -> clim. mode='space': cl@im -> cl im."""

    def __init__(self, mode):
        self.mode = mode

    def __call__(self, text):
        return _PUNCT.sub("" if self.mode == "delete" else " ", text)


VARIANTS = {"current": None, "strip_delete": StripPunct("delete"), "strip_space": StripPunct("space")}

# ---------------- Q1 ----------------
rows = []
for seed in SEEDS:
    X_tr, X_te, y_tr, y_te = load_sms(seed)
    for variant, norm in VARIANTS.items():
        for name in ["nb", "lr", "svm"]:
            m = make_model(name, normalizer=norm, seed=seed).fit(X_tr, y_tr)
            rows.append({"seed": seed, "variant": variant, "model": name,
                         "vocab": len(m["vec"].vocabulary_),
                         **classification_metrics(y_te, m.predict(X_te))})
d1 = pd.DataFrame(rows)
(ROOT / "results").mkdir(exist_ok=True)
d1.to_csv(ROOT / "results" / "decision_q1_strip_punct.csv", index=False)
print("Q1: clean test metrics, mean over 5 seeds")
print(d1.groupby(["model", "variant"])[["vocab", "accuracy", "recall", "f1"]].mean().round(4).to_string())

# ---------------- Q2 ----------------
X_tr, _, y_tr, _ = load_sms(42)
cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
grids = {
    "nb": {"clf__alpha": [0.01, 0.1, 0.5, 1.0]},
    "lr": {"clf__C": [0.1, 1, 10, 100], "clf__class_weight": [None, "balanced"]},
    "svm": {"clf__C": [0.1, 1, 10], "clf__class_weight": [None, "balanced"]},
}
rows = []
for variant in ["current", "strip_delete"]:
    for name, grid in grids.items():
        # zero_division warnings are expected: LR with C=0.1 and no class weight predicts no spam at all
        gs = GridSearchCV(make_model(name, normalizer=VARIANTS[variant]), grid, cv=cv,
                          scoring={"f1": "f1", "recall": "recall", "precision": "precision",
                                   "accuracy": "accuracy"}, refit=False, n_jobs=-1)
        gs.fit(X_tr, y_tr)
        r = gs.cv_results_
        for i, params in enumerate(r["params"]):
            rows.append({"variant": variant, "model": name,
                         **{k.replace("clf__", ""): str(v) for k, v in params.items()},
                         **{m: r[f"mean_test_{m}"][i] for m in ["f1", "recall", "precision", "accuracy"]},
                         "f1_std": r["std_test_f1"][i]})
d2 = pd.DataFrame(rows)
d2.to_csv(ROOT / "results" / "decision_q2_cv.csv", index=False)
print("\nQ2: 5-fold CV on seed-42 TRAIN only (spam-class metrics)")
print(d2.round(4).to_string(index=False))
