"""Model factory and the uniform spam score (P1).

Attacks and defenses always operate on RAW TEXT before the vectorizer.
The optional `normalizer` (defense D1) runs inside the vectorizer's preprocessor, so a fitted
Pipeline takes raw strings and can be saved with joblib.
NOTE: the normalizer must be picklable (a class with __call__, not a closure).
"""
import numpy as np
from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline
from sklearn.svm import LinearSVC

VEC_KW = dict(stop_words="english", min_df=2, max_df=0.95)


class _Preprocessor:
    """normalizer (optional) then lowercase. Picklable if the normalizer is."""

    def __init__(self, normalizer):
        self.normalizer = normalizer

    def __call__(self, text):
        if self.normalizer is not None:
            text = self.normalizer(text)
        return text.lower()


def make_model(name, normalizer=None, seed=42):
    """name in {"nb","lr","svm"} -> sklearn Pipeline."""
    vkw = dict(VEC_KW)
    if normalizer is not None:
        vkw["preprocessor"] = _Preprocessor(normalizer)
    else:
        vkw["lowercase"] = True

    if name == "nb":
        return Pipeline([("vec", CountVectorizer(**vkw)),
                         ("clf", MultinomialNB(alpha=0.1, fit_prior=True))])
    if name == "lr":
        return Pipeline([("vec", TfidfVectorizer(**vkw)),
                         ("clf", LogisticRegression(C=1.0, max_iter=1000, random_state=seed))])
    if name == "svm":
        return Pipeline([("vec", TfidfVectorizer(**vkw)),
                         ("clf", LinearSVC(C=1.0))])
    raise ValueError(f"unknown model {name!r}")


def spam_score(model, texts):
    """Higher = more spam-like (works for all 3 models)."""
    texts = list(texts)
    if hasattr(model, "decision_function"):
        return np.asarray(model.decision_function(texts))
    lp = model.predict_log_proba(texts)
    return lp[:, 1] - lp[:, 0]
