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
- Clean spam recall: NB 0.933, LR 0.926, SVM 0.899 (`results/compendium_*`). Before Q2, LR had
  97.8% accuracy and still missed 16% of spam (recall 0.839): accuracy hides recall.
- Cohen's kappa: NB 0.937, LR 0.908, SVM 0.932; majority baseline 0.
- **Duplicates:** 5,574 rows but only 5,171 unique (403 duplicates). **135 test messages (33 spam)
  appear verbatim in train.** Clean accuracy is optimistic. Report it and run the de-duplicated check.
- Top spam tokens: claim, prize, 150p, tone, 18, guaranteed, cs, 500, 1000, awarded, uk, landline.
- Top ham tokens: gt, lt, da, lor, later, amp, ask, doing, cos, home, said, come, morning, lol.
  (`gt` / `lt` are HTML-escaped `&gt;` `&lt;` artifacts in the dataset. Worth one sentence in the paper.)

## 3. Tokenization and punctuation (important for attacks)

The default CountVectorizer token pattern is `\b\w\w+\b`: tokens of 2 or more word characters.
Punctuation splits words, and single characters are dropped. The professor's brief also requires
**stripping punctuation**, which can mean two things. They behave very differently:

| Attacked word | Current tokens | Strip by **space** (`cl@im` → `cl im`) | Strip by **delete** (`cl@im` → `clim`) |
| --- | --- | --- | --- |
| `f.r.e.e` | none (word vanishes) | none (word vanishes) | `free` (attack undone) |
| `cl@im` | `cl`, `im` | `cl`, `im` | `clim` |
| `fr33` | `fr33` | `fr33` | `fr33` |
| `clаim` (Cyrillic а) | `clаim` | `clаim` | `clаim` |

Measured on clean data, all 5 seeds (`results/decision_q1_strip_punct.csv`):

| Model | Current: acc / spam recall | Strip by space | Strip by delete |
| --- | --- | --- | --- |
| NB | 0.9839 / 0.929 | identical | 0.9831 / 0.924 |
| LR | 0.9718 / 0.796 | identical | 0.9683 / **0.766** |
| SVM | 0.9848 / 0.894 | identical | 0.9849 / 0.895 |

- **Strip by space gives exactly the current results.** Our pipeline already behaves this way; we
  only need to make the step explicit.
- **Strip by delete hurts LR by 3 recall points** and NB slightly. It glues URLs and prices into
  unique tokens (`www.getzed.co.uk` → `wwwgetzedcouk`), destroying spam signals like `www` and `uk`.
- Deleting punctuation *does* undo separator attacks. The normalization defense (D1) does the same
  thing, but only when the result is a known word. That is the principled version, and it belongs
  in the defense, not the base model.

Cyrillic letters count as `\w`, so homoglyph words become new tokens the model has never seen. That
is why homoglyphs are so effective against bag-of-words.

### 3.1 Hyperparameter evidence (Q2)

5-fold stratified CV on the **seed-42 training set only**; the test set was never touched
(`results/decision_q2_cv.csv`, `scripts/decisions_q1_q2.py`). Spam-class F1 ± std over folds:

| Model | Setting | CV F1 | CV recall | Note |
| --- | --- | --- | --- | --- |
| NB | alpha 0.1 (spec) | 0.927 ± 0.006 | 0.920 | |
| NB | alpha 1.0 (best) | 0.932 ± 0.006 | 0.923 | within noise of 0.1, so keep the spec |
| LR | C=1, no weighting (spec) | 0.838 ± 0.013 | **0.729** | misses 27% of spam |
| LR | C=1, balanced | 0.927 ± 0.010 | 0.921 | |
| LR | C=10, balanced | **0.939 ± 0.014** | 0.923 | chosen: simplest within 1 std of best |
| LR | C=100, balanced (best) | 0.943 ± 0.013 | 0.925 | |
| LR | C=0.1, no weighting | 0.003 | 0.002 | predicts no spam at all |
| SVM | C=1, no weighting (spec) | 0.941 ± 0.006 | 0.901 | chosen: ties the best |
| SVM | C=10, no weighting (best) | 0.942 ± 0.012 | 0.913 | |

Rule used: pick the smallest C (strongest regularization) whose CV F1 is within one standard
deviation of the best. Why LR needs class weights: with C=1 the 13% spam class is
under-weighted, and the default 0.5 threshold sends borderline spam to ham. Fixing it now means
the attacks start from a fair baseline; otherwise LR would look "robust" only because it already
misses so much spam. These CV tables also fill the brief's "best hyperparameter configuration
tried" row.

## 4. Decisions

| ID | Decision | Status | Recommendation |
| --- | --- | --- | --- |
Decisions are numbered Q1 to Q6 so they never clash with the defenses D1 and D2.

| ID | Decision | Status | Recommendation |
| --- | --- | --- | --- |
| Q1 | Strip-punctuation in the base pipeline (the brief requires it) | **decided (4 Dec, lead)**, in `src/models.py` | Yes, **by space**: add an explicit step that replaces punctuation with a space. Same numbers as now, complies with the brief, and keeps the base model honest. Evidence in Section 3 |
| Q2 | Hyperparameters and `class_weight` | **decided (4 Dec, lead)**, in `src/config.py` | See Section 3.1. NB: keep alpha 0.1. LR: **C=10, class_weight="balanced"**. SVM: keep C=1, no weighting |
| Q3 | Hand-crafted features (caps, `!`, URLs), the brief's Challenge | **open** | Not in the main grid. Discuss in Challenges. Optional stretch: test whether they resist A1/A2 |
| Q4 | Team split | **decided (4 Dec)** | Keep the 5 headings and give one attack to each model owner (`implementationPlan.md` Section 2) |
| Q5 | Notebook name | **open** | `notebooks/Project_21_<Surname>.ipynb` as the brief asks |
| Q6 | Main-table attack strengths | **frozen (4 Dec)** | A1 = 0.6, A2 = 10, A3 = 2: the pre-registered middle settings, not picked from results |
| Q7 | A1 target words | **decided (4 Dec), from training data only** | `top_spam_words`: frequent alphabetic spam words (`attackSpec.md` A1) |
| Q8 | A3 targets | **decided (4 Dec)** | Any word; the black-box attacker finds important words by querying |
| Q9 | When to build the UI | **decided (4 Dec)** | Day 6, a simple app that shows everything. Not before |
| — | Seeds 42, 1, 2, 3, 4. Seed 42 is primary | decided | — |
| — | Attacks modify test spam only; augmentation uses training spam only | decided | — |

When a decision is made, change its status to **decided (date, who)**.

### 4.1 What changed in the code with Q1/Q2 (4 Dec)

- Every model now runs: optional defense normalizer -> strip punctuation (by space) -> lowercase.
  The normalizer runs first, so it still sees `f.r.e.e`.
- Hyperparameters moved to `src/config.py` (`NB_PARAMS`, `LR_PARAMS`, `SVM_PARAMS`). LR is now
  `C=10, class_weight="balanced"`.
- Effect on seed 42: NB and SVM are unchanged to 4 decimals. LR spam recall 0.839 -> 0.926,
  precision 1.000 -> 0.914, accuracy unchanged at 0.9785. LR now trades a few false alarms
  (13 ham flagged) for catching 13 more spam.

## 5. Rules (from DETAILED_PLAN.md, still binding)

- One branch per person. PR into `main`, reviewed by someone else. No direct commits to `main`.
- Attacks and defenses work on raw text, before the vectorizer.
- Never type a number into the paper by hand. It comes from a file in `results/`.
- `config.py` strengths are frozen on Day 3.
- `make_normalizer` returns a picklable class with `__call__`, not a closure.
- Blocked for more than an hour? Say so in the group chat right away.

## 6. Known issues in the code

- `src/run_grid.py`: D1 receives only top spam + ham tokens (about 210 words) as "vocab". It
  should receive the full training vocabulary. (P4)
- `scripts/decisions_q1_q2.py` reproduces the Q1/Q2 evidence (about 1 minute).
- The `combined` attack is A1, then A3, then A2. After A1 obfuscates target words, A3 may find
  fewer targets. This is expected; mention it.

## 6b. Findings so far (seed 42, for the Discussion)

Every number below comes from `results/`. These are seed-42 numbers; the 5-seed CIs come on Day 5.

1. **A2 good-word insertion is by far the strongest single attack**, and NB is hit hardest
   (recall 0.933 → 0.443 at k = 10, 0.027 at k = 20). This matches Lowd & Meek (2005): NB adds up
   per-word evidence, so enough ham words outweigh the spam words.
2. **A1 obfuscation barely hurts NB** (0.933 → 0.879 even when every target word is changed),
   but hurts LR (→ 0.711) and SVM (→ 0.624) much more. Open question for P1/P3: why? Hint: NB
   ignores unknown words and still sees numbers, prices and codes; TF-IDF models are
   length-normalized and lean harder on a few strong words.
3. **A3 synonym swap hurts SVM most** (0.899 → 0.604 at 3 swaps). About 190 queries per message.
   Some swaps break the meaning (`Expires` → `Die`); the human evaluation must measure it.
4. **The combined attack is devastating:** recall 0.04 to 0.11 for every model.
5. **D2 adversarial training recovers most of it:** combined-attack recall 0.78 to 0.80. But:
   - **D2 has seen these exact attacks** (same word pool, same strengths). The
     leave-one-attack-out test (P4, Day 4) is the honest check of generalization.
   - **A3 recovers least** (NB 0.812 → 0.832), because at test time A3 attacks the defended model
     itself (adaptive), while the training copies were made against the undefended model.
   - **NB pays a clean cost:** accuracy 0.986 → 0.970 (−1.6 points, inside the 2-point budget).
     Training on spam padded with ham words teaches NB that those words also appear in spam, so
     more real ham gets flagged. LR and SVM pay nothing (−0.1 to +0.2 points).

## 7. Commands

```bash
source .venv/bin/activate
pytest -q                          # 19 tests
python scripts/baseline.py         # split check + clean baselines
python scripts/compendium.py       # professor's Section 7 tables for all 3 models
python scripts/attack_checkpoint.py   # Day 2 gate + 10 readable samples per attack
python scripts/damage_vs_strength.py  # figure + CSV
python -m src.run_grid --seed 42   # fills whatever grid cells are implemented
```
