"""Data loading and token helpers (P1)."""
from pathlib import Path

import numpy as np
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.model_selection import train_test_split

from .config import A1_MIN_SPAM_DOCS, TEST_SIZE, TOP_HAM_K, TOP_SPAM_K

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "SMSSpamCollection"


def load_raw(path=DATA_PATH):
    """Return (texts, labels) with label 1 = spam, 0 = ham."""
    texts, labels = [], []
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            line = line.rstrip("\n")
            if not line:
                continue
            label, _, text = line.partition("\t")
            texts.append(text)
            labels.append(1 if label == "spam" else 0)
    return texts, np.array(labels)


def load_sms(seed=42, dedup=False):
    """-> X_train, X_test, y_train, y_test (lists of str / numpy arrays, stratified 80/20).
    Seed 42 must give 4,459 train / 1,115 test. dedup=True drops exact duplicate messages
    (first occurrence kept) before splitting: the leakage sensitivity check."""
    texts, y = load_raw()
    if dedup:
        seen, keep = set(), []
        for i, t in enumerate(texts):
            if t not in seen:
                seen.add(t)
                keep.append(i)
        texts, y = [texts[i] for i in keep], y[keep]
    X_train, X_test, y_train, y_test = train_test_split(
        texts, y, test_size=TEST_SIZE, stratify=y, random_state=seed
    )
    return list(X_train), list(X_test), np.asarray(y_train), np.asarray(y_test)


def _log_odds(X_train, y_train):
    """Smoothed per-token log-odds of spam vs ham, from TRAINING data only."""
    cv = CountVectorizer(lowercase=True, stop_words="english", min_df=2)
    X = cv.fit_transform(X_train)
    y = np.asarray(y_train)
    spam_counts = np.asarray(X[y == 1].sum(axis=0)).ravel() + 1.0
    ham_counts = np.asarray(X[y == 0].sum(axis=0)).ravel() + 1.0
    lo = np.log(spam_counts / spam_counts.sum()) - np.log(ham_counts / ham_counts.sum())
    return np.array(cv.get_feature_names_out()), lo


def top_spam_tokens(X_train, y_train, k=TOP_SPAM_K):
    """Log-odds ranked spam-indicative tokens, stopwords removed."""
    vocab, lo = _log_odds(X_train, y_train)
    return list(vocab[np.argsort(-lo)[:k]])


def top_ham_tokens(X_train, y_train, k=TOP_HAM_K):
    """Log-odds ranked ham-indicative tokens, stopwords removed."""
    vocab, lo = _log_odds(X_train, y_train)
    return list(vocab[np.argsort(lo)[:k]])


def top_spam_words(X_train, y_train, k=TOP_SPAM_K, min_spam_docs=A1_MIN_SPAM_DOCS):
    """A1 targets: log-odds ranked spam WORDS (alphabetic, 3+ letters) that occur in at least
    `min_spam_docs` training spam messages. top_spam_tokens is dominated by rare numbers and codes
    (150p, 08000930705) that cannot be obfuscated as words and appear in few messages."""
    cv = CountVectorizer(lowercase=True, stop_words="english", min_df=2)
    X = cv.fit_transform(X_train)
    y = np.asarray(y_train)
    vocab = cv.get_feature_names_out()
    spam_docs = np.asarray((X[y == 1] > 0).sum(axis=0)).ravel()
    spam_counts = np.asarray(X[y == 1].sum(axis=0)).ravel() + 1.0
    ham_counts = np.asarray(X[y == 0].sum(axis=0)).ravel() + 1.0
    lo = np.log(spam_counts / spam_counts.sum()) - np.log(ham_counts / ham_counts.sum())
    keep = [i for i in np.argsort(-lo)
            if vocab[i].isalpha() and len(vocab[i]) >= 3 and spam_docs[i] >= min_spam_docs]
    return [str(vocab[i]) for i in keep[:k]]
