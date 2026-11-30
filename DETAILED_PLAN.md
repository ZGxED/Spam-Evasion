# Evasion-Proof Spam Detection: Detailed 7-Day Plan

**Full title for the professor:** *Evasion-Proof Spam Detection: Adversarial Attacks and Defenses on Classical ML Classifiers* **Course link:** extends Project 21 (SMS Spam Detection) of the AI compendium, Dr. Mohamed Elhamahmy. **Team:** 5 people. **Time:** 7 days. **Scope:** SMS Spam only. SpamAssassin (Project 29) is a stretch goal on Day 7.

Names: fill in below and keep this file in the repo root.

| Tag | Person | Main role |
| --- | --- | --- |
| P1 | \_\_\_\_\_\_\_\_ | Data, baselines, then the live demo |
| P2 | \_\_\_\_\_\_\_\_ | Attacks A: obfuscation and good-word insertion |
| P3 | \_\_\_\_\_\_\_\_ | Attack B: synonym swaps, then the normalization defense |
| P4 | \_\_\_\_\_\_\_\_ | Defense: adversarial training |
| P5 | \_\_\_\_\_\_\_\_ | Evaluation, statistics, final paper merge |

---

## 1. The research question and claims

**Question:** How easily can a spammer fool classic text classifiers, and how much of the damage can cheap defenses undo?

**Claims the project must prove with numbers (nothing else counts as "works"):**

1. Baseline models are accurate on clean SMS but lose a large share of spam recall under attack.
2. At least one defense recovers a meaningful part of that loss.
3. The defense costs little on clean data (target: under 2 points of accuracy).
4. The improvement is not luck (5 seeds, confidence intervals, McNemar test).

**Targets (goals, not promises):** spam recall about 95% clean, below 60% under attack, above 85% after defense. If reality differs, report reality. A well-explained failure still scores.

---

## 2. Fixed experimental design

Decide these once. Changing them after seeing results is tuning on the test set.

### 2.1 Data

- SMS Spam Collection, 5,574 messages (747 spam, 4,827 ham).
- Split: stratified 80/20. Seed 42 is the **primary split** and must reproduce the compendium: **4,459 train / 1,115 test**.
- Four more seeds for statistics: **42, 1, 2, 3, 4**.
- Known issue: the dataset contains duplicate messages, which can inflate clean accuracy. Mention it in Limitations. If time allows (Day 7), rerun the primary split with duplicates removed.

### 2.2 Models (3)

| Model | Features | Settings |
| --- | --- | --- |
| Multinomial Naive Bayes | `CountVectorizer(lowercase=True, stop_words='english', min_df=2, max_df=0.95)` | `alpha=0.1, fit_prior=True` (compendium spec) |
| Logistic Regression | `TfidfVectorizer` with the same vocabulary settings | `C=1.0, max_iter=1000, random_state=seed` |
| Linear SVM | same TF-IDF | `LinearSVC(C=1.0)` |

Every model is a single sklearn `Pipeline`. **Attacks and defenses always operate on raw text before the vectorizer.**

### 2.3 Attacks (3)

All attacks modify **only spam messages in the test set** (ham untouched), and must keep the message readable and spam-like to a human.

| Attack | What it does | Strength setting |
| --- | --- | --- |
| A1 Obfuscation | Replaces letters in spam-indicative words with look-alikes (`free` to `fr33`, `f.r.e.e`, `fгee` with a Cyrillic letter) | probability each target word is changed: 0.3, 0.6, 1.0 |
| A2 Good-word insertion | Appends harmless ham-typical words to the end of the message | k = 5, 10, 20 words |
| A3 Synonym swap | Greedily replaces spam-indicative words with WordNet synonyms, keeping only swaps that lower the spam score | max swaps = 1, 2, 3 |
| Combined | A1, then A3, then A2 applied in sequence | the middle setting of each |

**Main-table setting (freeze on Day 3):** pick one strength per attack, e.g. A1 = 0.6, A2 = 10, A3 = 2. The other strengths are used only for the damage-vs-strength plot on the baselines.

### 2.4 Defenses (2, plus their combination)

- **D1 Normalization:** clean the text before the vectorizer (Section 5, Day 4).
- **D2 Adversarial training:** add attacked copies of *training* spam to the training set and retrain.
- **D1+D2** combined.

### 2.5 The experiment grid

Per seed: 3 models x 4 configurations (base, +D1, +D2, +D1+D2) x 5 test conditions (clean, A1, A2, A3, combined) = **60 cells**. P5 writes one script that fills the whole grid and saves it to `results/grid_seed{S}.csv`.

### 2.6 Metrics (exact definitions)

- **Accuracy**, **spam precision / recall / F1** on the test set (attacked spam plus untouched ham).
- **Attack success rate (ASR)** = (spam that was caught before the attack AND missed after it) / (spam caught before the attack).
- **Clean cost** = clean accuracy of the defended model minus clean accuracy of the base model.

```python
def attack_success_rate(y_true, pred_clean, pred_adv):
    caught = (y_true == 1) & (pred_clean == 1)
    return float(((pred_adv == 0) & caught).sum() / max(caught.sum(), 1))
```

---

## 3. Repository layout and the interface contract

Parallel work only works if everyone codes against the same function signatures. **P1 must push the skeleton by the end of Day 1.**

```
spam-evasion/
├── README.md              # how to run everything in one command
├── DETAILED_PLAN.md       # this file
├── requirements.txt
├── data/                  # SMSSpamCollection (do not edit)
├── src/
│   ├── data.py            # load_sms(seed) and token helpers
│   ├── models.py          # make_model(name), spam_score(model, texts)
│   ├── attacks.py         # obfuscate, add_good_words, synonym_swap
│   ├── defenses.py        # make_normalizer(vocab), augment_train
│   ├── metrics.py         # all metric functions
│   └── run_grid.py        # fills the experiment grid for one seed
├── notebooks/
│   └── main.ipynb         # runs everything top to bottom (course deliverable)
├── demo/app.py            # Streamlit demo
├── results/               # CSVs, plots, logs (generated, committed)
├── human_eval/            # meaning-preservation sheet
└── paper/                 # IEEE manuscript
```

**Signatures everyone codes against:**

```python
# src/data.py
def load_sms(seed=42):
    """-> X_train, X_test, y_train, y_test  (lists of str / numpy arrays, stratified 80/20)"""
def top_spam_tokens(X_train, y_train, k=60):   # log-odds ranked, stopwords removed
def top_ham_tokens(X_train, y_train, k=150):

# src/models.py
def make_model(name, normalizer=None):          # name in {"nb","lr","svm"} -> sklearn Pipeline
def spam_score(model, texts):                   # higher = more spam-like (works for all 3 models)

# src/attacks.py  (every attack has the SAME shape)
def obfuscate(texts, strength, seed, targets):      # -> list[str]
def add_good_words(texts, k, seed, ham_tokens):     # -> list[str]
def synonym_swap(texts, max_swaps, model, targets): # -> list[str]

# src/defenses.py
def make_normalizer(vocab):                          # -> function(str) -> str
def augment_train(X_train, y_train, attacks, seed):  # -> X_aug, y_aug
```

`spam_score` implementation hint: use `decision_function` if the model has it, otherwise `predict_log_proba(...)[:,1] - predict_log_proba(...)[:,0]`.

**Git rules:** one branch per person (`p1-data`, `p2-attacks`, ...). Merge into `main` by pull request, reviewed by one other person. Never commit directly to `main` after Day 1. Never hand-type a number into the paper: it must come from a file in `results/`.

---

## 4. Team routine (every day)

- **Standup, 15 minutes, same time daily:** what I finished, what I am doing, what blocks me.
- **Evening push:** everything finished goes to `main` before sleeping.
- **Blocked for over 1 hour?** Say so in the group chat. Do not wait for the standup.
- **Estimated effort:** about 3 to 4 hours per person per day. Day 6 is heavier (writing).

---

## 5. Day-by-day plan

### Day 1: Foundation

**Goal:** everyone can run baselines and has the skeleton to code against.

| Who | Task | Done when |
| --- | --- | --- |
| All | Pick roles, create the Git repo, agree on this plan, share `requirements.txt` (`pandas numpy scikit-learn matplotlib seaborn nltk statsmodels streamlit jupyter`) | Everyone can `git pull` and run `import sklearn` |
| P1 | Download the data. Implement `load_sms`, `make_model`, `spam_score`. Reproduce the three baselines on seed 42 | Train 4,459 / test 1,115. Clean metrics printed for NB, LR, SVM. Skeleton pushed to `main` |
| P1 | `top_spam_tokens` and `top_ham_tokens` (log-odds from training data only) | Returns ranked lists; look at them and sanity-check (words like `free`, `claim`, `txt` should appear) |
| P5 | Write `metrics.py`: accuracy, precision, recall, F1, ASR, clean cost | Unit-tested on a tiny hand-made example |
| P2, P3, P4 | Read the compendium's Project 21. Install NLTK WordNet (`nltk.download('wordnet')`). Sketch your attack/defense on paper | Each person can explain their method in 2 minutes |

**Day 1 gate:** the skeleton is on `main`. If not, Day 2 is blocked.

### Day 2: Build the attacks (checkpoint day)

**Goal:** prove the attacks actually hurt a model.

- **P2 : `obfuscate`.**
  - Leet map: `a: @,4 e: 3 i: 1,! o: 0 s: $,5 l: 1`.
  - Also two non-leet tricks: separators (`f.r.e.e`) and one Cyrillic homoglyph.
  - Targets = words from `top_spam_tokens`. Each target word changes with probability `strength`.
  - Seeded with `random.Random(seed)` so results are reproducible.
- **P2 : `add_good_words`.** Appends `k` random words sampled from `top_ham_tokens` (choose words that survive the stopword filter, otherwise the attack does nothing).
- **P3 : `synonym_swap`.**
  - For each target word in the message, get WordNet synonyms. Try each candidate and keep it only if `spam_score` drops. Stop after `max_swaps`.
  - It is a black-box query attack: it uses only the model's score, not its weights.
- **P1 :** freeze the test set and write a 10-line notebook cell that applies any attack to the seed-42 test spam and prints recall before and after for one model.
- **P4 :** read about adversarial training; draft `augment_train` (see Day 3). Also draft the loop that retrains a pipeline on augmented data.
- **P5 :** start `run_grid.py` skeleton: loops over models, configurations, and conditions, and saves a CSV.

**Day 2 checkpoint (do it honestly):**

1. Print 10 attacked spam messages per attack. Do they still read like the same message?
2. Does Naive Bayes spam recall drop by at least 10 points under at least one attack?

**If an attack does not hurt:** raise strength, target more words, or use white-box weights (for LR/SVM take the largest-weight spam features as targets). Fix this before moving on. If nothing hurts after real effort, that itself is a finding (report it), but you would then pivot the defense story, so tell the team on Day 2, not Day 5.

### Day 3: Measure the damage

**Goal:** the "attacked" half of the results is complete.

| Who | Task | Done when |
| --- | --- | --- |
| P2, P3 | Final versions of all three attacks. Freeze strengths for the main table | Attack parameters written in `src/config.py` and not changed afterwards |
| P5 | Run baselines x conditions (clean, A1, A2, A3, combined) on seed 42 | `results/grid_seed42_base.csv` exists and is committed |
| P5 | Damage-vs-strength plot for the three baselines | `results/damage_vs_strength.png` |
| P4 | `augment_train`: for each training spam message, create attacked copies and add them with label spam. Use a seed different from the test seed | Retrained NB on augmented data runs and predicts |
| P1 | Start the Streamlit demo skeleton (text box, model dropdown, spam score) | `streamlit run demo/app.py` opens |

```python
def augment_train(X_train, y_train, attacks, seed):
    spam = [t for t, y in zip(X_train, y_train) if y == 1]
    extra = [atk(t) for atk in attacks for t in spam]   # each atk wraps one attack+settings
    return list(X_train) + extra, list(y_train) + [1] * len(extra)
```

**Rule:** attacked data is generated from **training** spam only. Never train on anything derived from the test set.

### Day 4: Build the defenses

**Goal:** both defenses work and the full grid is filled for seed 42.

- **P3 : D1 normalization** (`make_normalizer(vocab)`), applied before the vectorizer. Steps in order:
  1. Unicode `NFKC` normalization and a small homoglyph map (`а`->`a`, `е`->`e`, `о`->`o`, `р`->`p`, `с`->`c`, `х`->`x`).
  2. Collapse separated letters, but only keep the collapse if the result is a known word:

     ```python
     SEP = re.compile(r'\b(?:\w[\s.\-_*]){2,}\w\b')
     def collapse(m):
         s = re.sub(r'[\s.\-_*]', '', m.group())
         return s if s in vocab else m.group()
     ```
  3. Reverse leet **only if the converted token is in the training vocabulary and the original is not**. This avoids breaking legitimate tokens like `150p` or `4u`.
  4. Lowercase and squeeze repeated letters (`freeee` to `free`).
- **P4 : D2 adversarial training.** Retrain all three models on augmented training data using all three attacks. Evaluate on the attacked test set.
- **P4 (nice to have): leave-one-attack-out.** Train on two attacks, test on the third. This shows whether the defense generalizes to attacks it never saw, and is your strongest result if it works.
- **P5 :** run the entire grid for seed 42 (60 cells) with a single command and save `results/grid_seed42.csv`. Draft the before/after bar chart.
- **P1 :** connect the demo to the saved models (use `joblib`), with a toggle "defended model on/off" and buttons for each attack.

**Done when:** one CSV contains all 60 cells and you can answer "did defense help, and by how much?" for each model.

### Day 5: Prove it

**Goal:** statistical evidence and a working demo.

- **P5 : seeds and confidence intervals.** Run seeds 42, 1, 2, 3, 4. Report mean and 95% CI per cell: `mean +/- 2.776 * std / sqrt(5)` (t-value for 4 degrees of freedom).
- **P5 : McNemar test.** On seed 42, compare base vs defended predictions on the same attacked spam:

  ```python
  from statsmodels.stats.contingency_tables import mcnemar
  # b = base correct & defended wrong, c = base wrong & defended correct
  result = mcnemar([[both_right, b], [c, both_wrong]], exact=True)
  print(result.pvalue)
  ```

  Also report in how many of the 5 seeds `p < 0.05`.
- **P2 and P3 : human evaluation.** Each person samples 10 attacked messages per attack (30 total) into `human_eval/sheet.csv`. **Cross-rate:** P2 rates P3's samples and P3 rates P2's. Score 1 to 3: 3 = same meaning and still looks like spam, 2 = readable but altered, 1 = broken. Report the share rated 2 or 3.
- **P1 : demo finished.** Type a message, see model score, apply an attack, watch the score change, switch on the defense. Test it on a second laptop.
- **P4 :** finish leave-one-attack-out and any plots.

### Day 6: Write

**Goal:** a complete paper draft and a demo recording.

- Everyone writes their own section **from the saved files** (see Section 8). P5 merges into the IEEE template and writes the abstract and discussion.
- **P1 :** record a 2 to 3 minute screen recording of the demo (speak while recording: the problem, one attack succeeding, the defense catching it).
- **P5 :** final figures and tables exported at high resolution from `results/`.
- Everyone reviews one other person's section for mistakes.

### Day 7: Buffer and rehearse

- **Fresh-clone test:** someone who did not write the code clones the repo on a clean environment and runs `main.ipynb` top to bottom. Every failure goes in a list and is fixed.
- Fix broken figures, typos, missing references. Fill any remaining placeholder.
- Rehearse the presentation twice, 5 minutes each, with every person speaking.
- **Stretch only if all of the above is done:** SpamAssassin cross-dataset test (P1): run the trained SMS models on a SpamAssassin sample and report the drop. Or the duplicate-removal sensitivity check.

---

## 6. Evidence checklist (what you show the professor)

Each item must exist as a file.

| # | Evidence | File |
| --- | --- | --- |
| 1 | One notebook that reproduces everything | `notebooks/main.ipynb` |
| 2 | Baseline reproduces compendium split (4,459 / 1,115) | notebook cell + `results/baseline_seed42.csv` |
| 3 | Damage table (clean vs attacked) for 3 models | `results/grid_seed42.csv` |
| 4 | Before/after defense table, 5 seeds with 95% CI | `results/summary_ci.csv` |
| 5 | McNemar p-values | `results/mcnemar.csv` |
| 6 | Damage vs attack strength plot | `results/damage_vs_strength.png` |
| 7 | Confusion matrices (base, attacked, defended) | `results/cm_*.png` |
| 8 | Human meaning-preservation scores | `human_eval/sheet.csv` + summary |
| 9 | Demo recording | `demo/demo.mp4` |
| 10 | Logs and seeds used | `results/logs/` |

**Table to fill in per model:**

| Metric | Clean | Attacked | Defended (best config) |
| --- | --- | --- | --- |
| Accuracy |  |  |  |
| Spam recall |  |  |  |
| Spam F1 |  |  |  |
| Attack success rate | n/a |  |  |

---

## 7. Risks and what to do

| Risk | Sign | Response |
| --- | --- | --- |
| Attacks do not hurt | Recall drops under 10 points on Day 2 | Strengthen the attack, use white-box targets, or report the model as robust and shift focus to which attack is strongest |
| Attacks change the meaning | Human rating mostly 1 | Reduce strength, restrict to fewer words, report the trade-off honestly |
| Normalization breaks real words | Clean accuracy falls over 2 points | Keep the vocabulary check in step 3, drop the aggressive steps |
| Adversarial training overfits to the three attacks | Great on seen attacks, poor on leave-one-out | Report it; it is a real finding |
| Test-set leakage | Defended model suspiciously perfect | Check that no attacked copy of any test message entered training |
| One person stuck | Someone blocked over 1 hour | Pair on it the same day |
| Paper left to the end | Day 6 starts with nothing written | Everyone drafts their section skeleton on Day 4 |
| Environment problems | "works on my machine" | Pin versions in `requirements.txt`, run the fresh-clone test on Day 7 |

---

## 8. Paper structure and who writes what

Use the IEEE template. It must also cover the compendium's nine required sections, so the professor sees both.

| Compendium section | Our paper section | Writer |
| --- | --- | --- |
| Description | Abstract and Introduction | P5 |
| Problem Statement | Introduction: research question and threat model | P1 |
| Challenges | Related ideas: why short SMS text is hard, and why attacks work | P1 |
| Dataset | Dataset and split | P1 |
| Preprocessing | Features and normalization | P1 and P3 |
| Implementation | Attacks (P2, P3), Defenses (P3, P4), Models (P1) | as listed |
| Results | Experimental setup, tables, figures, statistics | P5 |
| Discussion | Which attack is strongest and why, defense trade-offs, human evaluation, limitations | all, merged by P5 |
| Conclusion | Summary and future work (SpamAssassin, embeddings, transformers) | P5 |

**Limitations to state plainly:** SMS only; duplicates in the dataset; attacks are simple rule-based or greedy ones; the adversary is simulated, not a real spammer; results hold for these three classic models only.

---

## 9. Definition of done

The project is finished when **all** of these are true:

- [ ] A person who did not write the code runs the notebook and gets the same tables.
- [ ] Every number in the paper traces to a file in `results/`.
- [ ] The baseline matches the compendium split (4,459 / 1,115).
- [ ] All three attacks, both defenses, all three models appear in the final table.
- [ ] Confidence intervals and at least one McNemar test are reported.
- [ ] Human meaning check is done and reported.
- [ ] Demo works live and a recording exists as backup.
- [ ] Limitations section is honest.
- [ ] Every team member can explain every part of the project in one minute.

---

## 10. One paragraph to tell the professor

> "We extend Project 21 (SMS Spam Detection). We train three classic classifiers (Naive Bayes, Logistic Regression, Linear SVM), then attack them with three realistic evasion techniques: character obfuscation, good-word insertion, and synonym swaps. We measure how much spam recall and accuracy collapse, then defend with text normalization and adversarial training. Every result is averaged over five random splits with confidence intervals and a McNemar significance test, checked by a human meaning-preservation study, and shown in a live demo. The goal is to show that accuracy alone is not security."