"""Evasion attacks. Owners: A1 obfuscate P3, A2 add_good_words P1, A3 synonym_swap P2.
Specification and review: P5 (see attackSpec.md, the contract every attack follows).

Every attack:
  * takes a list of SPAM texts and returns a list of the same length (the caller never passes ham);
  * works on raw text, before any vectorizer;
  * is deterministic: the randomness of one message depends only on (seed, that message), so the
    result does not depend on the order or the batch the message arrives in;
  * keeps the message readable and still spam to a human (checked in human_eval/).
"""
import random
import re
from functools import lru_cache

import numpy as np

_WORD = re.compile(r"\w+")


def _rng(seed, text):
    """Per-message RNG. str seeds are hashed with SHA-512, so this is stable across runs."""
    return random.Random(f"{seed}|{text}")


# ---------------------------------------------------------------------------
# A1 obfuscation (P3)
# ---------------------------------------------------------------------------
LEET = {"a": ["@", "4"], "e": ["3"], "i": ["1", "!"], "o": ["0"], "s": ["$", "5"], "l": ["1"]}
# Latin -> Cyrillic (or Ukrainian i / Macedonian s) look-alikes. Defense D1 must map these back.
HOMOGLYPHS = {"a": "а", "e": "е", "o": "о", "p": "р", "c": "с", "x": "х", "y": "у", "i": "і",
              "s": "ѕ", "A": "А", "E": "Е", "O": "О", "P": "Р", "C": "С", "X": "Х", "B": "В",
              "H": "Н", "K": "К", "M": "М", "T": "Т"}
A1_TRICKS = ("leet", "separator", "homoglyph")


def obfuscate_word(word, rng, trick=None):
    """Apply one trick to one word. trick=None picks one of the applicable tricks at random.
      leet       every occurrence of ONE letter: claim -> cl4im, free -> fr33
      separator  dots between all characters: free -> f.r.e.e
      homoglyph  ONE letter becomes a Cyrillic look-alike: claim -> clаim
    """
    lower = word.lower()
    leetable = sorted({c for c in lower if c in LEET})
    homo_pos = [i for i, c in enumerate(word) if c in HOMOGLYPHS]
    options = [t for t, ok in (("leet", leetable), ("separator", len(word) >= 2),
                               ("homoglyph", homo_pos)) if ok]
    if trick is None:
        if not options:
            return word
        trick = rng.choice(options)
    elif trick not in options:
        return word
    if trick == "leet":
        letter = rng.choice(leetable)
        sub = rng.choice(LEET[letter])
        return "".join(sub if c.lower() == letter else c for c in word)
    if trick == "separator":
        return ".".join(word)
    i = rng.choice(homo_pos)
    return word[:i] + HOMOGLYPHS[word[i]] + word[i + 1:]


def obfuscate(texts, strength, seed, targets, trick=None):
    """A1. Each word whose lowercase form is in `targets` is obfuscated with probability
    `strength` (0 = no change, 1 = every target word). `trick` forces one trick (for analysis);
    by default each word gets a random applicable trick. -> list[str]"""
    tset = {t.lower() for t in targets}
    out = []
    for text in texts:
        rng = _rng(seed, text)

        def sub(m):
            w = m.group()
            if w.lower() in tset and rng.random() < strength:
                return obfuscate_word(w, rng, trick)
            return w

        out.append(_WORD.sub(sub, text))
    return out


# ---------------------------------------------------------------------------
# A2 good-word insertion (P1)
# ---------------------------------------------------------------------------
# HTML-escape leftovers in the dataset (&lt; &gt; &amp;): top "ham" tokens, but no human writes them.
_ARTIFACTS = {"gt", "lt", "amp", "nbsp", "quot", "apos"}


def good_word_pool(ham_tokens):
    """The words A2 may append: alphabetic, 2+ letters (they must survive the tokenizer and the
    stop-word filter; top_ham_tokens already removed stop words), no HTML artifacts."""
    return [w for w in ham_tokens if w.isalpha() and len(w) >= 2 and w not in _ARTIFACTS]


def add_good_words(texts, k, seed, ham_tokens):
    """A2. Append k distinct words sampled from the good-word pool to each message. -> list[str]"""
    pool = good_word_pool(ham_tokens)
    if k > len(pool):
        raise ValueError(f"k={k} but only {len(pool)} usable ham words")
    out = []
    for text in texts:
        words = _rng(seed, text).sample(pool, k)
        out.append(f"{text} {' '.join(words)}" if k else text)
    return out


# ---------------------------------------------------------------------------
# A3 synonym swap (P2)
# ---------------------------------------------------------------------------
MAX_SYNONYMS = 15  # candidates per word: bounds the number of model queries


@lru_cache(maxsize=None)
def synonyms(word):
    """Single-word WordNet synonyms of `word` (lowercase, alphabetic, not the word itself)."""
    from nltk.corpus import wordnet as wn

    try:
        synsets = wn.synsets(word)
    except LookupError as e:
        raise RuntimeError('WordNet missing: python -c "import nltk; nltk.download(\'wordnet\')"') from e
    out = []
    for s in synsets:
        for lemma in s.lemmas():
            n = lemma.name().lower()
            if n.isalpha() and n != word and n not in out:
                out.append(n)
    return tuple(out[:MAX_SYNONYMS])


def _match_case(src, new):
    if len(src) > 1 and src.isupper():
        return new.upper()
    if src[:1].isupper():
        return new.capitalize()
    return new


def synonym_swap(texts, max_swaps, model, targets=None, stats=None):
    """A3. Greedy black-box query attack. At each step, try every (word, synonym) replacement,
    query the model's spam score for all candidates at once, and keep the single replacement that
    lowers the score the most. Stop after `max_swaps` swaps or when no candidate lowers the score.
    Each word position is swapped at most once.

    targets: None (default) = any alphabetic word of 3+ letters may be swapped, the attacker finds
             the important words through the queries. A list = only those words (lowercase).
    stats:   optional dict; receives "queries", "messages" and "swaps" totals.
    -> list[str]"""
    from .models import spam_score

    tset = None if targets is None else {t.lower() for t in targets}
    out, queries, swaps = [], 0, 0
    for text in texts:
        cur = text
        cur_score = spam_score(model, [cur])[0]
        queries += 1
        used = set()
        for _ in range(max_swaps):
            spans = list(_WORD.finditer(cur))
            cands = []
            for idx, m in enumerate(spans):
                w = m.group()
                lw = w.lower()
                if idx in used or not lw.isalpha() or len(lw) < 3:
                    continue
                if tset is not None and lw not in tset:
                    continue
                for syn in synonyms(lw):
                    cands.append((idx, cur[:m.start()] + _match_case(w, syn) + cur[m.end():]))
            if not cands:
                break
            scores = spam_score(model, [c for _, c in cands])
            queries += len(cands)
            j = int(np.argmin(scores))
            if scores[j] >= cur_score:
                break
            cur, cur_score = cands[j][1], scores[j]
            used.add(cands[j][0])
            swaps += 1
        out.append(cur)
    if stats is not None:
        stats["queries"] = stats.get("queries", 0) + queries
        stats["messages"] = stats.get("messages", 0) + len(texts)
        stats["swaps"] = stats.get("swaps", 0) + swaps
    return out
