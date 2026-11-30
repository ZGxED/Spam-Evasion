"""Day 1 gate: reproduce the compendium split and the three baselines on seed 42.
    python scripts/baseline.py   -> prints metrics, writes results/baseline_seed42.csv
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import pandas as pd

from src.data import load_sms, top_ham_tokens, top_spam_tokens
from src.metrics import classification_metrics
from src.models import make_model

X_tr, X_te, y_tr, y_te = load_sms(42)
print(f"train {len(X_tr)} / test {len(X_te)}  (expected 4459 / 1115)")
assert (len(X_tr), len(X_te)) == (4459, 1115), "split does not match the compendium"

rows = []
for name in ["nb", "lr", "svm"]:
    m = make_model(name).fit(X_tr, y_tr)
    rows.append({"model": name, **classification_metrics(y_te, m.predict(X_te))})
df = pd.DataFrame(rows)
print(df.round(4).to_string(index=False))
(ROOT / "results").mkdir(exist_ok=True)
df.to_csv(ROOT / "results" / "baseline_seed42.csv", index=False)

print("\ntop spam tokens:", top_spam_tokens(X_tr, y_tr, 15))
print("top ham tokens: ", top_ham_tokens(X_tr, y_tr, 15))
