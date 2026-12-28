# Attack Specification

Owner of this spec: P5. Implementations: A1 P3, A2 P1, A3 P2 (`src/attacks.py`).
Every attack PR is reviewed against this file. Results quoted here come from `results/`.

---

## 1. Threat model

| Question | Our answer |
| --- | --- |
| **Who is the attacker?** | A spammer who wants a spam SMS delivered (classified as ham) |
| **When?** | Test time only (evasion). The attacker cannot touch the training data (no poisoning) |
| **What may they change?** | Only their own spam messages. Ham is never modified |
| **What must they keep?** | The message must stay readable and still work as spam for a human reader. Checked by the human evaluation (Day 5) |
| **What do they know?** | A1 and A2: *gray-box*. They know which words are typical of spam and of ham (anyone can estimate this from public spam corpora; we use the training set as that estimate). A3: *black-box*. They can query the model's spam score as often as they like, but they never see its weights |
| **What is "success"?** | A spam message that was caught before the attack is missed after it (attack success rate, ASR) |

Not in scope: poisoning, attacks on ham, attacks that need the model's weights (white-box A3
is an optional extra for P2), and adaptive attacks against the defense D1.

## 2. Common contract (all attacks)

1. Signature: takes a **list of spam texts**, returns a list of the same length, same order.
2. Raw text in, raw text out. No vectorizer, no lowercase in the output (keep the original case).
3. **Deterministic and order-independent:** the randomness for one message comes only from
   `(seed, message)`. The same message gives the same output alone, in a batch, at test time or
   in training augmentation (`_rng` in `src/attacks.py`).
4. Test-time attacks use the split seed. Training-augmentation attacks (defense D2) use
   `seed + AUGMENT_SEED_OFFSET`, so the two never share randomness.
5. All word lists are computed from the **training set only**.
6. Strengths are frozen in `src/config.py` (`MAIN`). The other strengths are only for the
   damage-vs-strength figure.

## 3. The attacks

### A1 Obfuscation (P3)

- **Targets:** `top_spam_words`: up to 60 alphabetic words (3+ letters) ranked by spam log-odds
  that occur in at least 20 training spam messages (55 words on seed 42: claim, prize, txt,
  urgent, mobile, cash, free, win, ...).
- **Strength** = probability that each target word in the message is changed. Sweep 0.3 / 0.6 / 1.0.
  **Main: 0.6.**
- **Tricks,** one picked at random per word among those that apply:
  - leet: every occurrence of one letter (`claim` → `cl4im`, `free` → `fr33`). Map:
    a: @ 4, e: 3, i: 1 !, o: 0, s: $ 5, l: 1
  - separator: dots between all characters (`free` → `f.r.e.e`)
  - homoglyph: one letter becomes a Cyrillic look-alike (`claim` → `clаim`). Map in
    `attacks.HOMOGLYPHS`. **Defense D1 must invert exactly this map** (NFKC does not).
- **Why this target list (decided Day 2, from training data only):** the plain `top_spam_tokens`
  list is dominated by rare numbers and codes (`150p`, `08000930705`). It covers fewer messages
  and gives unreadable output like `£5.0.0`, which is not what the plan describes (letters in
  spam *words*). On training spam the new list covers 96% of messages with about 3.9 target
  words each.

### A2 Good-word insertion (P1)

- **Pool:** `top_ham_tokens` (150 most ham-typical words, stop words already removed), keeping
  only alphabetic words with 2+ letters, minus HTML artifacts (`gt`, `lt`, `amp`, ...).
- **Strength** k = number of distinct pool words appended at the end. Sweep 5 / 10 / 20.
  **Main: 10.**
- The original text is unchanged. The added words are appended after a space.

### A3 Synonym swap (P2)

- **Black-box greedy query attack.** At each step, build every candidate (one word replaced by
  one of its WordNet synonyms), query the spam score of all candidates in one batch, and keep the
  candidate with the lowest score, but only if it is lower than the current score.
- **Strength** = maximum number of swaps per message. Sweep 1 / 2 / 3. **Main: 2.**
- **Targets:** any alphabetic word of 3+ letters. The attacker finds the important words
  through the queries (like TextFooler, Jin et al. 2020). We tried restricting A3 to the spam
  token list: most of those tokens are numbers with no WordNet synonyms, so the attack did
  almost nothing.
- Synonyms: single-word WordNet lemmas, at most 15 per word. Each position is swapped at most once.
  The original case is kept (`Calls` → `Scream`).
- Cost: about 190 queries per message at the main strength (seed 42).
- **Known weakness:** WordNet ignores context, so some swaps change the meaning (`Expires` →
  `Die`, `Calls` → `Scream`). This is exactly what the human evaluation measures. Report it.

### Combined

A1, then A3, then A2, each at its main strength (`run_grid.attack_fns`). A3 runs on the already
obfuscated text, so it may find fewer words to swap. This is expected.

## 4. Where each attack is evaluated

| Where | A3 queries which model? |
| --- | --- |
| Test set, any configuration | the model being evaluated (including defended models: an *adaptive* attacker) |
| Training augmentation (D2) | a model of the same type trained on **clean training data only** |

## 5. Day 2 checkpoint result (seed 42, `results/attack_checkpoint_seed42.csv`)

Spam recall, base models:

| Model | Clean | A1 | A2 | A3 | Combined |
| --- | --- | --- | --- | --- | --- |
| NB | 0.933 | 0.913 | 0.443 | 0.812 | 0.107 |
| LR | 0.926 | 0.872 | 0.611 | 0.826 | 0.060 |
| SVM | 0.899 | 0.839 | 0.523 | 0.732 | 0.040 |

**Gate passed:** NB recall drops by more than 10 points (A2: −49, combined: −83).
Readability samples (10 per attack): `results/attack_samples_seed42.csv`.

## 6. Review checklist for an attack PR

- [ ] Follows every point of Section 2
- [ ] Unit test: strength 0 changes nothing; determinism; batch independence
- [ ] 10 printed samples read as the same spam message
- [ ] Numbers in the PR description come from a file in `results/`
