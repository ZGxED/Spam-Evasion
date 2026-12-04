import numpy as np
import pytest

from src.data import load_sms, top_ham_tokens, top_spam_tokens
from src.metrics import attack_success_rate, classification_metrics, clean_cost
from src.models import make_model, spam_score


def test_split_matches_compendium():
    X_tr, X_te, y_tr, y_te = load_sms(42)
    assert (len(X_tr), len(X_te)) == (4459, 1115)
    assert y_tr.sum() + y_te.sum() == 747


def test_split_is_reproducible():
    assert load_sms(1)[1] == load_sms(1)[1]


def test_asr_hand_example():
    y = np.array([1, 1, 1, 1, 0])
    before = np.array([1, 1, 1, 0, 0])   # 3 caught
    after = np.array([0, 1, 0, 0, 0])    # 2 of those 3 now missed
    assert attack_success_rate(y, before, after) == pytest.approx(2 / 3)


def test_classification_metrics_hand_example():
    m = classification_metrics([1, 1, 0, 0], [1, 0, 0, 1])
    assert m["accuracy"] == 0.5 and m["recall"] == 0.5 and m["precision"] == 0.5


def test_clean_cost():
    assert clean_cost(0.97, 0.98) == pytest.approx(-0.01)


@pytest.mark.parametrize("name", ["nb", "lr", "svm"])
def test_models_fit_and_score(name):
    X_tr, X_te, y_tr, y_te = load_sms(42)
    m = make_model(name).fit(X_tr, y_tr)
    assert m.score(X_te, y_te) > 0.95
    s = spam_score(m, X_te)
    assert s[y_te == 1].mean() > s[y_te == 0].mean()


def test_token_lists_sane():
    X_tr, _, y_tr, _ = load_sms(42)
    spam = top_spam_tokens(X_tr, y_tr, 60)
    assert any(w in spam for w in ("free", "claim", "txt", "prize"))
    assert not set(spam) & set(top_ham_tokens(X_tr, y_tr, 60))


# --- base pipeline (Q1, Q2) and compendium metrics -------------------------
def test_strip_punct_by_space():
    from src.models import _Preprocessor
    pre = _Preprocessor()
    assert pre("Cl@im your PRIZE!") == "cl im your prize "
    assert pre("f.r.e.e") == "f r e e"


def test_normalizer_runs_before_punctuation_is_stripped():
    from src.models import _Preprocessor

    class Collapse:  # stand-in for defense D1: needs to see the dots
        def __call__(self, t):
            return t.replace("f.r.e.e", "free")

    assert _Preprocessor(Collapse())("win f.r.e.e cash") == "win free cash"


def test_model_with_preprocessor_is_picklable():
    import pickle
    X_tr, X_te, y_tr, _ = load_sms(42)
    m = make_model("lr").fit(X_tr, y_tr)
    assert (pickle.loads(pickle.dumps(m)).predict(X_te[:20]) == m.predict(X_te[:20])).all()


def test_overall_metrics_hand_example():
    from src.metrics import overall_metrics
    m = overall_metrics([0, 0, 1, 1], [0, 0, 1, 1])
    assert m["accuracy"] == m["macro_f1"] == m["weighted_f1"] == m["kappa"] == 1.0
    assert overall_metrics([0, 0, 0, 1], [0, 0, 0, 0])["kappa"] == 0.0  # majority guess


def test_compendium_report_shapes():
    from src.metrics import compendium_report
    X_tr, X_te, y_tr, y_te = load_sms(42)
    rep = compendium_report("nb", X_tr, y_tr, X_te, y_te)
    assert rep["confusion"].loc["Column total", "Row total"] == 1115
    assert list(rep["per_class"]["class"]) == ["Ham", "Spam", "macro avg", "weighted avg"]
    assert 0.9 < rep["per_class"].loc[1, "roc_auc"] <= 1.0
    assert rep["split"]["train_samples"] == 4459
