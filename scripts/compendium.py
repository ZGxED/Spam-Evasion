"""Professor's Project 21 template, Section 7 tables, for every model on seed 42 (clean data).

    python scripts/compendium.py

Writes, per model m in {nb, lr, svm}:
    results/compendium_{m}_confusion.csv   7.2 confusion matrix with totals
    results/compendium_{m}_per_class.csv   7.3 per-class precision/recall/F1/support/ROC-AUC
and one file for all models:
    results/compendium_split.csv           7.1 data split summary
    results/compendium_overall.csv         7.4 accuracy, macro/weighted F1, kappa, timings,
                                           plus a majority-class baseline row (template 8(c))

Model owners: figures, top-5 features and the Discussion are yours; build them on these files.
Timings depend on the machine; report the machine in the paper.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import pandas as pd
from sklearn.dummy import DummyClassifier

from src.config import MODEL_NAMES, PRIMARY_SEED
from src.data import load_sms
from src.metrics import compendium_report, overall_metrics

OUT = ROOT / "results"
OUT.mkdir(exist_ok=True)

X_tr, X_te, y_tr, y_te = load_sms(PRIMARY_SEED)
split_rows, overall_rows = [], []
for name in MODEL_NAMES:
    rep = compendium_report(name, X_tr, y_tr, X_te, y_te, seed=PRIMARY_SEED)
    rep["confusion"].to_csv(OUT / f"compendium_{name}_confusion.csv")
    rep["per_class"].to_csv(OUT / f"compendium_{name}_per_class.csv", index=False)
    split_rows.append({"model": name, **rep["split"]})
    overall_rows.append({"model": name, **rep["overall"]})
    print(f"\n=== {name} ===")
    print(rep["confusion"].to_string())
    print(rep["per_class"].round(4).to_string(index=False))

dummy = DummyClassifier(strategy="most_frequent").fit(X_tr, y_tr)
overall_rows.append({"model": "majority_baseline", **overall_metrics(y_te, dummy.predict(X_te))})

pd.DataFrame(split_rows).to_csv(OUT / "compendium_split.csv", index=False)
overall = pd.DataFrame(overall_rows)
overall.to_csv(OUT / "compendium_overall.csv", index=False)
print("\n=== overall (7.4) ===")
print(overall.round(4).to_string(index=False))
