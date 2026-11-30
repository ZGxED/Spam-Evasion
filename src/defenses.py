"""Defenses (P3: normalization D1. P4: adversarial training D2)."""


def make_normalizer(vocab):
    """D1. Return a PICKLABLE callable str -> str (a class with __call__), applied before
    the vectorizer. Steps in order:
      1. NFKC + small Cyrillic homoglyph map
      2. collapse separated letters only if the result is in `vocab`
      3. reverse leet only if converted token is in vocab AND original is not
      4. lowercase + squeeze repeated letters
    """
    raise NotImplementedError("D1 make_normalizer: P3, Day 4")


def augment_train(X_train, y_train, attacks, seed):
    """D2. For every training spam message create attacked copies (one per attack in `attacks`,
    each a callable wrapping one attack + settings) and add them with label spam.
    Uses TRAINING spam only; never anything derived from the test set.
    -> X_aug, y_aug"""
    spam = [t for t, y in zip(X_train, y_train) if y == 1]
    extra = [atk(t) for atk in attacks for t in spam]
    return list(X_train) + extra, list(y_train) + [1] * len(extra)
