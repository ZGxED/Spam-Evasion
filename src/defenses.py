"""Defenses (P4: normalization D1 and adversarial training D2)."""
import itertools
import re
import unicodedata

from sklearn.feature_extraction.text import CountVectorizer

from .models import _Preprocessor

# ---------------------------------------------------------------------------
# D1 normalization
# ---------------------------------------------------------------------------
# Cyrillic / Greek / Ukrainian look-alikes -> Latin. NFKC does NOT do this (they are different
# letters, not compatibility forms). Covers the attack's map (attacks.HOMOGLYPHS) plus common
# extras from the Unicode confusables list, so the defense is not just "the attack's table reversed".
HOMOGLYPH_MAP = str.maketrans({
    "а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "х": "x", "у": "y", "і": "i", "ѕ": "s",
    "ј": "j", "һ": "h", "ԁ": "d", "ɡ": "g", "ν": "v", "ο": "o", "α": "a", "ι": "i", "κ": "k",
    "А": "A", "Е": "E", "О": "O", "Р": "P", "С": "C", "Х": "X", "В": "B", "Н": "H", "К": "K",
    "М": "M", "Т": "T", "І": "I", "Ѕ": "S", "Ј": "J", "Α": "A", "Β": "B", "Ε": "E", "Ζ": "Z",
    "Η": "H", "Ι": "I", "Κ": "K", "Μ": "M", "Ν": "N", "Ο": "O", "Ρ": "P", "Τ": "T", "Χ": "X",
})
# Letters separated by single separators: f.r.e.e, F R E E, f-r-e-e, f*r*e*e
SEP = re.compile(r"\b(?:\w[\s.\-_*]){2,}\w\b")
# Leet: each symbol -> the letters it can stand for ('1' is ambiguous)
UNLEET = {"@": "a", "4": "a", "3": "e", "1": "il", "!": "i", "0": "o", "$": "s", "5": "s"}
_LEET_TOKEN = re.compile(r"[A-Za-z0-9@$!]+")
_RUN3 = re.compile(r"(\w)\1{2,}")
MAX_LEET_CANDIDATES = 32


class Normalizer:
    """D1. Picklable callable str -> str, applied before punctuation stripping and the vectorizer.

    Steps, in order:
      1. Unicode NFKC + homoglyph map            clаim -> claim
      2. collapse separated letters, ONLY if the joined word is in `vocab`
                                                 f.r.e.e -> free, but 'u r a' stays
      3. reverse leet, ONLY if the token is not in `vocab` and the result is
                                                 cl4im -> claim, fr33 -> free, but 150p and 2nite stay
      4. squeeze 3+ repeated letters, ONLY if the result is in `vocab`
                                                 freeee -> free
    The vocabulary guards (steps 2 to 4) keep legitimate SMS tokens intact, which is what keeps the
    clean-accuracy cost small.
    """

    def __init__(self, vocab):
        self.vocab = frozenset(w.lower() for w in vocab)

    # -- step 2
    def _collapse(self, m):
        s = re.sub(r"[\s.\-_*]", "", m.group())
        return s if s.lower() in self.vocab else m.group()

    # -- step 3
    def _unleet(self, m):
        tok = m.group()
        low = tok.lower()
        if low in self.vocab or not any(c in UNLEET for c in low) or not any(c.isalpha() for c in low):
            return tok
        trail = ""
        if low.endswith("!") and len(low) > 1:  # "fr33!" -> also try the word without the '!'
            options = [(low, ""), (low.rstrip("!"), tok[len(low.rstrip("!")):])]
        else:
            options = [(low, trail)]
        for body, trail in options:
            slots = [UNLEET.get(c, c) for c in body]
            for n, combo in enumerate(itertools.product(*slots)):
                if n >= MAX_LEET_CANDIDATES:
                    break
                cand = "".join(combo)
                if cand in self.vocab:
                    return cand + trail
        return tok

    # -- step 4
    def _squeeze(self, m):
        tok = m.group()
        if tok.lower() in self.vocab or not _RUN3.search(tok):
            return tok
        for cand in (_RUN3.sub(r"\1\1", tok), _RUN3.sub(r"\1", tok)):
            if cand.lower() in self.vocab:
                return cand
        return tok

    def __call__(self, text):
        text = unicodedata.normalize("NFKC", text).translate(HOMOGLYPH_MAP)
        text = SEP.sub(self._collapse, text)
        text = _LEET_TOKEN.sub(self._unleet, text)
        text = re.sub(r"\w+", self._squeeze, text)
        return text


def make_normalizer(vocab):
    """D1. -> picklable callable str -> str (see Normalizer)."""
    return Normalizer(vocab)


def training_vocab(X_train):
    """The 'known words' for D1: every token that occurs in at least 2 TRAINING messages, after the
    base preprocessing (strip punctuation by space, lowercase). Stop words are kept, so that
    e.g. 'f.o.r' can still collapse; the models drop them later anyway."""
    cv = CountVectorizer(preprocessor=_Preprocessor(), min_df=2)
    cv.fit(X_train)
    return set(cv.vocabulary_)


# ---------------------------------------------------------------------------
# D2 adversarial training
# ---------------------------------------------------------------------------
def augment_train(X_train, y_train, attacks, seed):
    """D2. For every training spam message create attacked copies (one per attack in `attacks`,
    each a callable wrapping one attack + settings) and add them with label spam.
    Uses TRAINING spam only; never anything derived from the test set.
    `seed` is kept for the interface; the callables already carry the augmentation seed.
    -> X_aug, y_aug"""
    spam = [t for t, y in zip(X_train, y_train) if y == 1]
    extra = [atk(t) for atk in attacks for t in spam]
    return list(X_train) + extra, list(y_train) + [1] * len(extra)
