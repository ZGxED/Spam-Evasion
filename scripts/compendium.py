"""Professor's Project 21 template, Section 7 tables, for every model on seed 42 (clean data).

    python scripts/compendium.py

Writes, per model m in {nb, lr, svm}:
    results/compendium_{m}_confusion.csv   7.2 confusion matrix with totals
    results/compendium_{m}_per_class.csv   7.3 per-class precision/recall/F1/support/ROC-AUC
and one file for all models:
    results/compendium_split.csv           7.1 data split summary
    results/compendium_overall.csv         7.4 accuracy, macro/weighted F1, kappa, timings,
                                           plus a majority-class baseline row (template 8(c))
    results/eda.csv                        template step 5: shape, class counts, average length
    results/top_features.csv               template 8(b): top-5 spam and ham features per model
                                           (NB: log P(w|spam) - log P(w|ham); LR/SVM: coef_)
    results/nb_attributes.csv              template step 13: NB class priors, feature_log_prob_ shape

Model owners: figures, top-5 features and the Discussion are yours; build them on these files.
Timings depend on the machine; report the machine in the paper.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import numpy as np
import pandas as pd
from sklearn.dummy import DummyClassifier

from src.config import MODEL_NAMES, PRIMARY_SEED
from src.data import load_raw, load_sms
from src.metrics import compendium_report, overall_metrics

OUT = ROOT / "results"
OUT.mkdir(exist_ok=True)

# ---- EDA (template step 5) ------------------------------------------------------
texts, labels = load_raw()
df = pd.DataFrame({"text": texts, "label": np.where(labels == 1, "spam", "ham")})
df["chars"], df["words"] = df.text.str.len(), df.text.str.split().str.len()
eda = df.groupby("label").agg(messages=("text", "size"), avg_chars=("chars", "mean"),
                              avg_words=("words", "mean")).reset_index()
eda = pd.concat([eda, pd.DataFrame([{"label": "all", "messages": len(df),
                 "avg_chars": df.chars.mean(), "avg_words": df.words.mean()}])])
eda["share"] = eda.messages / len(df)
eda["duplicates"] = [int(df[df.label == "ham"].text.duplicated().sum()),
                     int(df[df.label == "spam"].text.duplicated().sum()),
                     int(df.text.duplicated().sum())]
eda.to_csv(OUT / "eda.csv", index=False)
print(eda.round(2).to_string(index=False))

X_tr, X_te, y_tr, y_te = load_sms(PRIMARY_SEED)
split_rows, overall_rows, feat_rows = [], [], []
for name in MODEL_NAMES:
    rep = compendium_report(name, X_tr, y_tr, X_te, y_te, seed=PRIMARY_SEED)
    rep["confusion"].to_csv(OUT / f"compendium_{name}_confusion.csv")
    rep["per_class"].to_csv(OUT / f"compendium_{name}_per_class.csv", index=False)
    split_rows.append({"model": name, **rep["split"]})
    overall_rows.append({"model": name, **rep["overall"]})
    model = rep["model"]
    vocab = model.named_steps["vec"].get_feature_names_out()
    clf = model.named_steps["clf"]
    if name == "nb":
        weight = clf.feature_log_prob_[1] - clf.feature_log_prob_[0]
        pd.DataFrame([{"class_prior_ham": np.exp(clf.class_log_prior_[0]),
                       "class_prior_spam": np.exp(clf.class_log_prior_[1]),
                       "feature_log_prob_shape": str(clf.feature_log_prob_.shape),
                       "alpha": clf.alpha}]).to_csv(OUT / "nb_attributes.csv", index=False)
    else:
        weight = clf.coef_[0]
    for side, order in (("spam", np.argsort(-weight)[:5]), ("ham", np.argsort(weight)[:5])):
        for rank, i in enumerate(order, 1):
            feat_rows.append({"model": name, "side": side, "rank": rank, "feature": vocab[i],
                              "weight": float(weight[i])})
    print(f"\n=== {name} ===")
    print(rep["confusion"].to_string())
    print(rep["per_class"].round(4).to_string(index=False))

dummy = DummyClassifier(strategy="most_frequent").fit(X_tr, y_tr)
overall_rows.append({"model": "majority_baseline", **overall_metrics(y_te, dummy.predict(X_te))})

pd.DataFrame(split_rows).to_csv(OUT / "compendium_split.csv", index=False)
feats = pd.DataFrame(feat_rows)
feats.to_csv(OUT / "top_features.csv", index=False)
print("\n=== top-5 features (8b) ===")
print(feats.pivot_table(index=["side", "rank"], columns="model", values="feature", aggfunc="first")
      .to_string())
overall = pd.DataFrame(overall_rows)
overall.to_csv(OUT / "compendium_overall.csv", index=False)
print("\n=== overall (7.4) ===")
print(overall.round(4).to_string(index=False))
