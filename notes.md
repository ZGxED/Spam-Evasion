# Notes

Shared facts, decisions and gotchas. If you learn something the rest of the team needs, add it here.

---

## 1. What we are building, in two sentences

The professor assigned **Project 21: SMS spam detection with Multinomial Naive Bayes** (compendium
template: notebook + IEEE manuscript with every `[INSERT]` filled). We deliver that in full, then
extend it: three classifiers (NB, LR, Linear SVM), three evasion attacks, two defenses, 5 seeds
with confidence intervals and McNemar tests. The question: *how easily can a spammer fool classic
text classifiers, and how much can cheap defenses recover?*

**Deadline:** official Mon 14 Dec 2026. Internal Thu 10 Dec. Fri 11 to Sun 13 is buffer only.

## 2. Key facts (measured, seed 42)

- 5,574 messages: 747 spam (13.4%), 4,827 ham. Split 4,459 / 1,115.
- Vocabulary after CountVectorizer(stop_words='english', min_df=2, max_df=0.95): **3,349 tokens**.
- A majority-class model scores about 86.6% accuracy with zero spam recall. Every accuracy must be
  read against that number.
- Clean spam recall: NB 0.933, LR 0.839, SVM 0.899. Accuracy hides this: LR is 97.8% accurate and
  still misses 16% of spam.
- **Duplicates:** 5,574 rows but only 5,171 unique (403 duplicates). **135 test messages (33 spam)
  appear verbatim in train.** Clean accuracy is optimistic. Report it and run the de-duplicated check.
- Top spam tokens: claim, prize, 150p, tone, 18, guaranteed, cs, 500, 1000, awarded, uk, landline.
- Top ham tokens: gt, lt, da, lor, later, amp, ask, doing, cos, home, said, come, morning, lol.
  (`gt` / `lt` are HTML-escaped `&gt;` `&lt;` artifacts in the dataset. Worth one sentence in the paper.)

## 3. Tokenization and punctuation (important for attacks)

The default CountVectorizer token pattern is `\b\w\w+\b`: tokens of 2 or more word characters.
Punctuation splits words, and single characters are dropped. The professor's brief also requires
**stripping punctuation**, which changes what attacks do:

| Attacked word | Current tokens | After strip-punctuation |
| --- | --- | --- |
| `f.r.e.e` | none (word vanishes) | `free` (attack undone) |
| `cl@im` | `cl`, `im` | `clim` |
| `fr33` | `fr33` | `fr33` |
| `clаim` (Cyrillic а) | `clаim` | `clаim` |

Cyrillic letters count as `\w`, so homoglyph words become new tokens the model has never seen. That
is why homoglyphs are so effective against bag-of-words.

## 4. Decisions

| ID | Decision | Status | Recommendation |
| --- | --- | --- | --- |
| D1 | Add strip-punctuation to the base pipeline (the brief requires it) | **open, decide Day 1** | Yes. Remove punctuation (replace with nothing) before tokenizing. Re-run baselines. Report it as a finding |
| D2 | `class_weight="balanced"` for LR / SVM | **open, decide Day 1 from train CV only** | Choose from 5-fold CV on train. Never revisit after seeing attacks |
| D3 | Hand-crafted features (caps, `!`, URLs), the brief's Challenge | **open** | Not in the main grid. Discuss in Challenges. Optional stretch: test whether they resist A1/A2 |
| D4 | Team split | **decided (4 Dec)** | Keep the 5 headings and give one attack to each model owner (`implementationPlan.md` Section 2) |
| D5 | Notebook name | **open** | `notebooks/Project_21_<Surname>.ipynb` as the brief asks |
| D6 | Main-table attack strengths | frozen on Day 3 | Currently A1 = 0.6, A2 = 10, A3 = 2 (`src/config.py`) |
| — | Seeds 42, 1, 2, 3, 4. Seed 42 is primary | decided | — |
| — | Attacks modify test spam only; augmentation uses training spam only | decided | — |

When a decision is made, change its status to **decided (date, who)**.

## 5. Rules (from DETAILED_PLAN.md, still binding)

- One branch per person. PR into `main`, reviewed by someone else. No direct commits to `main`.
- Attacks and defenses work on raw text, before the vectorizer.
- Never type a number into the paper by hand. It comes from a file in `results/`.
- `config.py` strengths are frozen on Day 3.
- `make_normalizer` returns a picklable class with `__call__`, not a closure.
- Blocked for more than an hour? Say so in the group chat right away.

## 6. Known issues in the code

- `src/run_grid.py:637`: D1 receives only top spam + ham tokens (about 210 words) as "vocab". It
  should receive the full training vocabulary. (P4)
- `src/run_grid.py:640`: D2 augments with A1 and A2 only. A3 is missing. (P4)
- `src/metrics.py` lacks macro/weighted F1, Kappa, ROC-AUC and timing, which the brief requires. (P5)
- `requirements.txt` has no pinned versions. (P5)
- The `combined` attack is A1, then A3, then A2. After A1 obfuscates target words, A3 may find
  fewer targets. This is expected; mention it.

## 7. Commands

```bash
source .venv/bin/activate
pytest -q                          # 9 tests
python scripts/baseline.py         # split check + clean baselines
python -m src.run_grid --seed 42   # fills whatever grid cells are implemented
```
