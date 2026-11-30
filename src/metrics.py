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
