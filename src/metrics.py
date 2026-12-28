"""All metric functions (P5)."""
import numpy as np
from sklearn.metrics import accuracy_score, precision_recall_fscore_support


def classification_metrics(y_true, y_pred):
    """Accuracy and spam (class 1) precision / recall / F1."""
    p, r, f, _ = precision_recall_fscore_support(
        y_true, y_pred, labels=[1], average=None, zero_division=0)
    return {"accuracy": float(accuracy_score(y_true, y_pred)),
            "precision": float(p[0]), "recall": float(r[0]), "f1": float(f[0])}


def attack_success_rate(y_true, pred_clean, pred_adv):
    """(spam caught before AND missed after) / (spam caught before)."""
    y_true, pred_clean, pred_adv = map(np.asarray, (y_true, pred_clean, pred_adv))
    caught = (y_true == 1) & (pred_clean == 1)
    return float(((pred_adv == 0) & caught).sum() / max(caught.sum(), 1))


def clean_cost(acc_defended_clean, acc_base_clean):
    """Clean accuracy of the defended model minus that of the base model."""
    return float(acc_defended_clean - acc_base_clean)


def mcnemar_pvalue(y_true, pred_base, pred_def):
    """Exact McNemar on the same samples. b = base right & defended wrong, c = the reverse."""
    from statsmodels.stats.contingency_tables import mcnemar

    y_true, pred_base, pred_def = map(np.asarray, (y_true, pred_base, pred_def))
    rb, rd = pred_base == y_true, pred_def == y_true
    table = [[int((rb & rd).sum()), int((rb & ~rd).sum())],
             [int((~rb & rd).sum()), int((~rb & ~rd).sum())]]
    return float(mcnemar(table, exact=True).pvalue)


def ci95(values):
    """mean and 95% CI half-width for n=5 seeds (t=2.776, df=4)."""
    v = np.asarray(values, dtype=float)
    return float(v.mean()), float(2.776 * v.std(ddof=1) / np.sqrt(len(v)))


# ---------------------------------------------------------------------------
# Compendium (Project 21 template, Section 7) metrics.
# ---------------------------------------------------------------------------
def overall_metrics(y_true, y_pred):
    """Template 7.4: accuracy, macro F1, weighted F1, Cohen's kappa."""
    from sklearn.metrics import cohen_kappa_score, f1_score

    return {"accuracy": float(accuracy_score(y_true, y_pred)),
            "macro_f1": float(f1_score(y_true, y_pred, average="macro")),
            "weighted_f1": float(f1_score(y_true, y_pred, average="weighted")),
            "kappa": float(cohen_kappa_score(y_true, y_pred))}


def per_class_table(y_true, y_pred, score=None, class_names=("Ham", "Spam")):
    """Template 7.3: precision / recall / F1 / support / ROC-AUC per class, plus macro and
    weighted rows. `score` = spam score (higher = spam); AUC is blank if score is None.
    In a binary task the ham AUC equals the spam AUC (ham score = -spam score)."""
    import pandas as pd
    from sklearn.metrics import roc_auc_score

    y_true, y_pred = np.asarray(y_true), np.asarray(y_pred)
    p, r, f, s = precision_recall_fscore_support(y_true, y_pred, labels=[0, 1], zero_division=0)
    auc = float(roc_auc_score(y_true, score)) if score is not None else np.nan
    rows = [{"class": class_names[i], "precision": p[i], "recall": r[i], "f1": f[i],
             "support": int(s[i]), "roc_auc": auc} for i in (0, 1)]
    for avg in ("macro", "weighted"):
        pa, ra, fa, _ = precision_recall_fscore_support(y_true, y_pred, average=avg, zero_division=0)
        rows.append({"class": f"{avg} avg", "precision": pa, "recall": ra, "f1": fa,
                     "support": int(s.sum()), "roc_auc": np.nan})
    return pd.DataFrame(rows)


def compendium_report(name, X_train, y_train, X_test, y_test, normalizer=None, seed=42):
    """Fit one model and return everything the template's Section 7 asks for.

    -> dict with keys: model (fitted), y_pred, score, split (7.1), confusion (7.2, DataFrame
       with totals), per_class (7.3, DataFrame), overall (7.4, dict incl. timings)."""
    import time

    import pandas as pd
    from sklearn.metrics import confusion_matrix

    from .models import make_model, spam_score

    model = make_model(name, normalizer=normalizer, seed=seed)
    t0 = time.perf_counter()
    model.fit(X_train, y_train)
    train_s = time.perf_counter() - t0
    t0 = time.perf_counter()
    y_pred = model.predict(X_test)
    infer_ms = 1000 * (time.perf_counter() - t0) / len(X_test)
    score = spam_score(model, X_test)

    cm = confusion_matrix(y_test, y_pred, labels=[0, 1])
    confusion = pd.DataFrame(cm, index=["Ham", "Spam"], columns=["Ham", "Spam"])
    confusion["Row total"] = confusion.sum(axis=1)
    confusion.loc["Column total"] = confusion.sum(axis=0)

    split = {"train_samples": len(X_train), "test_samples": len(X_test),
             "n_features": len(model.named_steps["vec"].vocabulary_),
             "random_seed": seed, "stratified": True}
    overall = {**overall_metrics(y_test, y_pred), "train_time_s": train_s,
               "inference_ms_per_sample": infer_ms}
    return {"model": model, "y_pred": y_pred, "score": score, "split": split,
            "confusion": confusion, "per_class": per_class_table(y_test, y_pred, score),
            "overall": overall}
