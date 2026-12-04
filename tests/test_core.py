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


# --- attacks (Day 2) --------------------------------------------------------
from src import attacks


def test_obfuscate_strength_bounds_and_determinism():
    texts = ["Claim your FREE prize now", "call to claim"]
    assert attacks.obfuscate(texts, 0.0, 1, ["claim", "free", "prize"]) == texts
    a = attacks.obfuscate(texts, 1.0, 1, ["claim", "free", "prize"])
    assert a == attacks.obfuscate(texts, 1.0, 1, ["claim", "free", "prize"])
    assert all(w not in a[0].lower().split() for w in ("claim", "free", "prize"))
    assert a[0].split()[1] == "your" and a[0].split()[-1] == "now"  # non-targets untouched
    # order/batch independent: the same message gives the same output alone or in a batch
    assert attacks.obfuscate([texts[1]], 1.0, 1, ["claim"])[0] == a[1]


def test_obfuscate_each_trick():
    import random
    rng = random.Random(0)
    assert attacks.obfuscate_word("free", rng, "separator") == "f.r.e.e"
    assert attacks.obfuscate_word("free", rng, "leet") == "fr33"
    h = attacks.obfuscate_word("claim", rng, "homoglyph")
    assert h != "claim" and len(h) == 5 and sum(a != b for a, b in zip(h, "claim")) == 1


def test_add_good_words():
    ham = ["gt", "lt", "home", "later", "lor", "sure", "ok", "da"]
    out = attacks.add_good_words(["WIN cash"], 3, 7, ham)[0]
    extra = out.split()[2:]
    assert out.startswith("WIN cash ") and len(extra) == 3 and len(set(extra)) == 3
    assert not set(extra) & {"gt", "lt"}  # HTML artifacts never used


def test_synonym_swap_lowers_score_within_budget():
    pytest.importorskip("nltk")
    try:
        attacks.synonym_swap.__globals__["synonyms"]("prize")
    except RuntimeError:
        pytest.skip("WordNet not downloaded")
    X_tr, X_te, y_tr, y_te = load_sms(42)
    m = make_model("nb").fit(X_tr, y_tr)
    spam = [t for t, y in zip(X_te, y_te) if y == 1][:15]
    stats = {}
    adv = attacks.synonym_swap(spam, 2, m, stats=stats)
    before, after = spam_score(m, spam), spam_score(m, adv)
    assert (after <= before + 1e-9).all() and (after < before).any()
    for o, a in zip(spam, adv):  # at most 2 words changed, word count unchanged
        ow, aw = o.split(), a.split()
        assert len(ow) == len(aw) and sum(x != y for x, y in zip(ow, aw)) <= 2
    assert stats["messages"] == 15 and stats["swaps"] <= 30


def test_a1_targets_are_frequent_spam_words():
    from src.data import top_spam_words
    X_tr, _, y_tr, _ = load_sms(42)
    w = top_spam_words(X_tr, y_tr)
    assert 40 <= len(w) <= 60 and all(x.isalpha() and len(x) >= 3 for x in w)
    assert {"claim", "prize"} <= set(w)


# --- defense D1 (Day 4) -----------------------------------------------------
def test_normalizer_undoes_each_a1_trick_and_keeps_sms_tokens():
    import pickle
    from src.defenses import make_normalizer
    n = make_normalizer({"free", "claim", "prize", "cash", "150p", "2nite", "win"})
    assert n("Cl4im your FRЕE рrize").lower() == "claim your free prize"  # leet + Cyrillic
    assert n("win f.r.e.e c4sh") == "win free cash"
    assert n("freeee") == "free"
    assert n("150p 2nite u r a") == "150p 2nite u r a"  # known tokens and non-words untouched
    assert pickle.loads(pickle.dumps(n))("fr33") == "free"


def test_normalizer_inverts_every_attack_homoglyph():
    from src.attacks import HOMOGLYPHS
    from src.defenses import HOMOGLYPH_MAP
    assert all(cyr.translate(HOMOGLYPH_MAP) == lat for lat, cyr in HOMOGLYPHS.items())


def test_dedup_split_has_no_overlap():
    X_tr, X_te, _, _ = load_sms(42, dedup=True)
    assert not set(X_tr) & set(X_te) and len(X_tr) + len(X_te) == 5171
