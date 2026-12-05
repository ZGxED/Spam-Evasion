# Notes

Shared facts, decisions and gotchas. If you learn something the rest of the team needs, add it here.

---

## 1. What we are building, in two sentences

The professor assigned **Project 21: SMS spam detection with Multinomial Naive Bayes** (compendium
template: notebook + IEEE manuscript with every `[INSERT]` filled). We deliver that in full, then
extend it: three classifiers (NB, LR, Linear SVM), three evasion attacks, two defenses, 5 seeds
with confidence intervals and McNemar tests. The question: *how easily can a spammer fool classic
text classifiers, and how much can cheap defenses recover?*

**Deadline:** two days from 5 Dec: Day 1 Sat 5, Day 2 Sun 6 (submit). Plan: `teamManual.md` Section 2.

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
| Q3 | Hand-crafted features (caps, `!`, URLs), the brief's Challenge | **decided (4 Dec)**: not in the main grid; discussed in the paper (Background, Discussion (e)) | Not in the main grid. Discuss in Challenges. Optional stretch: test whether they resist A1/A2 |
| Q4 | Team split | **decided (4 Dec)** | Keep the 5 headings and give one attack to each model owner (`implementationPlan.md` Section 2) |
| Q5 | Notebook name | **open** | Currently `notebooks/Project_21_SpamEvasion.ipynb`; rename to `Project_21_<Surname>.ipynb` (also in `scripts/build_notebook.py`) |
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

## 6. Known issues and gotchas

- The professor's loading line `pd.read_csv(..., sep='\t')` reads **5,572** rows, not 5,574: quote
  characters merge lines. Use `quoting=csv.QUOTE_NONE` (our `load_raw` parses by hand and is correct).
- The `combined` attack is A1, then A3, then A2. After A1 obfuscates target words, A3 may find
  fewer words to swap. This is expected; mention it.
- `scripts/decisions_q1_q2.py` reproduces the Q1/Q2 evidence (about 1 minute). Its committed CSVs
  were produced before Q1/Q2 were applied to the pipeline (historical record).
- Do not name a script after a standard-library module (we had `statistics.py`; it broke seaborn).
- D1's homoglyph map covers the attack's map plus common extras. A real attacker could use other
  Unicode look-alikes; that is an adaptive attack, out of scope (state it in Limitations).

## 6b. Findings (for the Discussion; 5-seed means unless marked seed 42)

Every number comes from `results/`; the paper takes them from `paper/generated/numbers.tex`.

1. **The combined attack is devastating:** spam recall 0.090 (NB), 0.042 (LR), 0.030 (SVM);
   attack success rate 90–97%. Under it, NB's ROC-AUC drops to 0.305 (seed 42): attacked spam looks
   *more* legitimate than real ham.
2. **A2 good-word insertion is the strongest single attack**, worst on NB (0.929 → 0.379). It matches
   Lowd & Meek (2005): NB sums per-word evidence.
3. **A1 obfuscation barely hurts NB** (0.914) but hurts LR (0.867) and SVM (0.812) more. At full
   strength (seed 42): NB 0.879, LR 0.711, SVM 0.624. NB ignores unknown words and still sees
   numbers, codes and other spam words; TF-IDF models are length-normalized and lean on a few words.
4. **A3 synonym swap hurts SVM most** (0.705). It costs about 188 queries per message, and some swaps
   break meaning (`Expires` → `Die`, `have won` → `hold advance`).
5. **D1 normalization undoes A1** (recall under A1 back within half a point of clean) at zero clean
   cost. Per trick (seed 42): leet and homoglyphs fully undone, separators mostly. D1 does nothing
   against A2/A3 (real words).
6. **D2 adversarial training** fixes A2 and most of the combined attack. **D1+D2 is best** under the
   combined attack: 0.809 / 0.838 / 0.835. McNemar: all 9 model-defense pairs significant in 5/5
   seeds under the combined attack; no pair ever goes the wrong way.
7. **Leave-one-attack-out (honest caveat):** D2 trained without A2 does not help against A2
   (NB 0.443 → 0.456, SVM 0.523 → 0.557) and makes LR *worse* (0.611 → 0.450). Adversarial training
   protects against the attacks it has seen.
8. **A3 recovers least under D2**, because at test time A3 re-attacks the defended model (adaptive),
   while the training copies were made against the undefended model.
9. **Clean cost:** LR and SVM none (even slightly positive). NB with D2 or D1+D2: −1.47 ± 0.41
   points. Inside the 2-point budget, but significant (McNemar on clean data b=23 vs c=5, Holm
   p=0.025): spam copies padded with ham words teach NB that those words also occur in spam.
10. **Duplicates:** removing them (seed 42) lowers clean recall by 2–4 points; every conclusion holds.

## 7. Commands

```bash
source .venv/bin/activate
pytest -q                               # 23 tests (incl. the UI smoke test)
python scripts/baseline.py              # split check + clean baselines
python scripts/compendium.py            # professor's Section 7 tables, EDA, top features
python scripts/attack_checkpoint.py     # attack gate, 10 samples per attack, A3 cost
python scripts/damage_vs_strength.py    # figure + CSV
python -m src.run_grid --all            # 60 cells x 5 seeds (about 3 minutes)
python -m src.run_grid --seed 42 --dedup
python scripts/stats_ci.py              # CIs, clean cost, McNemar + Holm
python scripts/extra_experiments.py     # leave-one-attack-out, A1 per trick
python scripts/figures.py               # all paper figures
python scripts/human_eval.py summary    # after the team has rated human_eval/sheet.csv
python scripts/paper_numbers.py         # paper/generated/ + paper/figures/
python scripts/build_notebook.py --execute   # rebuild and run the notebook (about 6 minutes)
streamlit run demo/app.py               # the final UI
```
