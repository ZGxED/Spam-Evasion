"""Evasion attacks (P3: obfuscate A1. P1: add_good_words A2. P2: synonym_swap A3. Spec and review: P5).
All attacks modify ONLY spam messages (the caller passes spam texts) and must keep
the message readable and spam-like to a human. Every attack is seeded.
"""


def obfuscate(texts, strength, seed, targets):
    """A1. Replace letters in words from `targets` with look-alikes
    (leet: a:@,4 e:3 i:1,! o:0 s:$,5 l:1; separators f.r.e.e; one Cyrillic homoglyph).
    Each target word changes with probability `strength`. Use random.Random(seed).
    -> list[str]"""
    raise NotImplementedError("A1 obfuscate: P3, Day 2")


def add_good_words(texts, k, seed, ham_tokens):
    """A2. Append k random words sampled from `ham_tokens` to each message.
    -> list[str]"""
    raise NotImplementedError("A2 add_good_words: P1, Day 2")


def synonym_swap(texts, max_swaps, model, targets):
    """A3. Greedy black-box attack: for target words try WordNet synonyms and keep a swap
    only if spam_score(model, ...) drops. Stop after max_swaps.
    -> list[str]"""
    raise NotImplementedError("A3 synonym_swap: P2, Day 2")
