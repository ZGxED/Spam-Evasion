"""Model factory and the uniform spam score (P1 to P3 own one model each; pipeline by P5).

Attacks and defenses always operate on RAW TEXT before the vectorizer.
Every pipeline runs the same preprocessor inside the vectorizer:

    normalizer (defense D1, optional) -> strip punctuation (by space) -> lowercase

The normalizer runs FIRST so it still sees the punctuation it has to undo (e.g. `f.r.e.e`).
"Strip punctuation" is the professor's required step. It replaces punctuation with a space
(decision Q1): this gives exactly the same tokens as before, while deleting punctuation would
cost LR about 3 recall points (results/decision_q1_strip_punct.csv).

A fitted Pipeline takes raw strings and can be saved with joblib.
NOTE: the normalizer must be picklable (a class with __call__, not a closure).
"""
import re
import string

import numpy as np
from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline
from sklearn.svm import LinearSVC

from .config import LR_PARAMS, NB_PARAMS, SVM_PARAMS

VEC_KW = dict(stop_words="english", min_df=2, max_df=0.95)

_PUNCT = re.compile(f"[{re.escape(string.punctuation)}]")


def strip_punct(text):
    """Replace ASCII punctuation with a space: `cl@im` -> `cl im`."""
    return _PUNCT.sub(" ", text)


class _Preprocessor:
    """normalizer (optional) -> strip punctuation -> lowercase. Picklable if the normalizer is."""

    def __init__(self, normalizer=None):
        self.normalizer = normalizer

    def __call__(self, text):
        if self.normalizer is not None:
            text = self.normalizer(text)
        return strip_punct(text).lower()


def make_model(name, normalizer=None, seed=42):
    """name in {"nb","lr","svm"} -> sklearn Pipeline. Hyperparameters live in config.py (Q2)."""
    vkw = dict(VEC_KW, preprocessor=_Preprocessor(normalizer))
    if name == "nb":
        return Pipeline([("vec", CountVectorizer(**vkw)),
                         ("clf", MultinomialNB(**NB_PARAMS))])
    if name == "lr":
        return Pipeline([("vec", TfidfVectorizer(**vkw)),
                         ("clf", LogisticRegression(random_state=seed, **LR_PARAMS))])
    if name == "svm":
        return Pipeline([("vec", TfidfVectorizer(**vkw)),
                         ("clf", LinearSVC(**SVM_PARAMS))])
    raise ValueError(f"unknown model {name!r}")


def spam_score(model, texts):
    """Higher = more spam-like (works for all 3 models)."""
    texts = list(texts)
    if hasattr(model, "decision_function"):
        return np.asarray(model.decision_function(texts))
    lp = model.predict_log_proba(texts)
    return lp[:, 1] - lp[:, 0]
