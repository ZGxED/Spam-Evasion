# Study Guide

The professor requires everyone to take part in the technical work, and in Q&A anyone can be asked
about any part. So this guide has two layers:

- **Part A, for everyone:** enough to explain the whole project in one minute and answer basic
  questions on any part. Budget about 4 to 5 hours, mostly on Day 1.
- **Part B, your own part:** deep enough to defend every design choice in your section. Budget
  about 3 to 4 hours, spread over Days 1 and 2.

Each topic ends with **"Be able to answer"** questions. If you can answer them without notes, you
have studied enough. The team split and its reasoning are in
[implementationPlan.md](implementationPlan.md) Section 2.

---

## The team split

| Person | Owns | Also builds |
| --- | --- | --- |
| P1 | Multinomial Naive Bayes, the compendium baseline | A2 good-word insertion, EDA, majority baseline, duplicate check |
| P2 | Logistic Regression | A3 synonym swap, ROC/PR curves |
| P3 | Linear SVM | A1 obfuscation, final UI (Day 6) |
| P4 | Defense techniques | D1 normalization, D2 adversarial training, leave-one-attack-out |
| P5 | Lead: architecture, attack design, final evaluation, main presenter | metrics, grid, statistics, notebook, paper merge |

---

## Part A: What everyone studies

### A1. The professor's brief and our extension (30 min)
Read `Prof. Look at the project.md`, then `implementationPlan.md` Section 1.
- Be able to answer: What does Project 21 require? What do we add on top, and why is it still
  Project 21? What is our research question and our four claims?

### A2. The dataset (30 min)
SMS Spam Collection (Almeida, Gómez Hidalgo & Yamakami, 2011): 5,574 messages, 13.4% spam.
- Class imbalance and why accuracy misleads (majority class scores about 86.6%).
- Stratified split, and why seed 42 must give 4,459 / 1,115.
- Duplicates and train/test leakage (see `notes.md` Section 2).
- Be able to answer: Why stratify? Why is 98% accuracy not impressive here? What does duplicate
  leakage do to our clean numbers, and in which direction?

### A3. Text to numbers (45 min)
- Bag-of-words. `CountVectorizer` and `TfidfVectorizer`: what `stop_words`, `min_df`, `max_df` do.
- TF-IDF formula in words: frequent in this message, rare across messages.
- Tokenization: the `\b\w\w+\b` pattern, and why `f.r.e.e` disappears and `fr33` becomes a new
  unknown token (`notes.md` Section 3).
- Fit on train only, transform test. Why this prevents leakage.
- Be able to answer: What happens to a word the vectorizer never saw in training? (This is the key
  to why obfuscation works.)

### A4. The three classifiers, one level deep (1 h)
You must explain all three at this level. Your own model goes much deeper in Part B.
- **Multinomial NB:** counts words per class, multiplies P(word | class) with Bayes' rule. Smoothing (alpha).
- **Logistic Regression:** a weighted sum of features passed through a sigmoid, giving a probability.
  Weights learned by minimizing log-loss. C = inverse regularization.
- **Linear SVM:** finds the hyperplane with the largest margin. No probabilities, only a signed
  distance (`decision_function`).
- All three are **linear** in the features: the spam score is a sum of per-word contributions.
  That is exactly why adding or hiding words moves the score.
- Be able to answer: Why can all three be fooled by changing a few words? What is our `spam_score`
  for each model (`src/models.py`)?

### A5. Metrics (45 min)
- Confusion matrix. Precision, recall and F1 for the spam class. Accuracy.
- What the brief adds: macro F1 vs weighted F1, Cohen's Kappa, ROC-AUC.
- Ours: **attack success rate** (ASR) and **clean cost** (`DETAILED_PLAN.md` Section 2.6).
- Be able to answer: Why is spam recall our headline metric under attack? What does Kappa = 0
  mean? What is the difference between ASR and a drop in recall?

### A6. Adversarial machine learning basics (1 h)
- Evasion attack (at test time) vs poisoning (at train time). We only do evasion.
- Threat model: the attacker edits only spam, wants it read as ham, and must keep it readable.
  Black-box (only scores) vs white-box (sees the weights).
- Our attacks: A1 obfuscation, A2 good-word insertion, A3 synonym swap, plus the combined attack.
- Our defenses: D1 normalization (undo tricks before vectorizing), D2 adversarial training (train
  on attacked copies).
- Read: Dalvi et al. 2004, *Adversarial Classification* (KDD); Lowd & Meek 2005, *Good Word
  Attacks on Statistical Spam Filters* (CEAS). Abstract and introduction are enough. Optional:
  Biggio & Roli 2018, *Wild Patterns*, Section 1 to 3.
- Be able to answer: Why is spam filtering naturally adversarial? Why must attacks keep meaning?
  Why must augmented data come only from training spam?

### A7. Statistics we report (30 min)
- 5 seeds, mean and 95% CI with t = 2.776 (df = 4). Why 5 runs instead of 1.
- McNemar test: compares two classifiers on the same samples, using only the disagreements.
  Dietterich 1998, *Approximate Statistical Tests for Comparing Supervised Classification Learning
  Algorithms* (read the McNemar section).
- Be able to answer: What does p < 0.05 mean in our McNemar test? Why not a plain t-test on
  accuracy?

### A8. The code and the workflow (30 min)
- Run the three commands in `notes.md` Section 7. Read `src/models.py`, `src/run_grid.py`,
  `src/config.py`.
- Git: your branch, pull requests, why no direct commits to `main`.
- Be able to answer: Walk through one grid cell from raw text to the CSV row.

---

## Part B: What each person studies for their own part

### P1: Multinomial Naive Bayes (+ A2, EDA, compendium baseline)
**Theory**
- Derive the NB decision: log P(spam) + Σ count(w)·log P(w | spam), compared with the same for ham.
- The "naive" independence assumption and why it still works for text.
- Laplace/Lidstone smoothing: why alpha = 0.1, and what alpha → 0 would do with unseen words.
- `fit_prior=True` and the 13% prior. `class_log_prior_` and `feature_log_prob_`.
- Top features as the log-probability ratio between spam and ham.
- Majority-class baseline (`DummyClassifier`).

**Your attack, A2 good-word insertion**
- Lowd & Meek 2005: read it fully, as it is the original attack on NB filters.
- Why appending ham words works: each word adds its log-ratio to the score, so enough ham words
  outweigh the spam words.
- Why the words must survive the stop-word filter (otherwise they have no effect).

**The compendium deliverable**
- Every `[INSERT]` in the brief's Section 7, and Discussion items (a) to (e) for NB.
- Train-only 5-fold CV for alpha (`GridSearchCV`).
- Duplicate check: `drop_duplicates`, then re-run seed 42.

**Be able to answer:** Why is NB especially vulnerable to good-word insertion? What happens to a
word with zero count in spam when alpha is 0? How does our NB compare with the majority baseline?

### P2: Logistic Regression (+ A3, ROC/PR curves)
**Theory**
- Sigmoid, log-loss, gradient descent (concept level). L2 regularization and C.
- Interpreting `coef_`: positive weights push toward spam. Top-5 features.
- Why LR recall is low here (0.84): the decision threshold of 0.5 with an imbalanced dataset.
  `class_weight="balanced"` and threshold moving. Our CV evidence is in `notes.md` Section 3.1.
- ROC curve vs precision-recall curve, and why PR is more informative under imbalance.

**Your attack, A3 synonym swap**
- WordNet with NLTK: synsets, lemmas, `wordnet.synsets(word)`.
- Greedy black-box search: try candidates, keep the one that lowers the score, stop at max_swaps.
  Count the model queries.
- Read: Jin et al. 2020, *Is BERT Really Robust?* (TextFooler), Sections 1 to 3, for the
  modern version of the same greedy idea.
- White-box variant: use the largest `coef_` tokens as targets.
- Meaning risk: WordNet synonyms can be wrong in context ("free" as in "free time").

**Be able to answer:** How many queries does A3 need per message? Why does a synonym fool the
model (hint: the synonym is not in the vocabulary, or has a smaller weight)? Black-box vs
white-box: which is stronger, and why?

### P3: Linear SVM (+ A1, final UI)
**Theory**
- Maximum margin, hinge loss, support vectors, C as the trade-off between margin and errors.
- `LinearSVC` vs `SVC(kernel="linear")`: same idea, different solver.
- No probabilities: AUC from `decision_function`, and calibration (`CalibratedClassifierCV`) if needed.
- Top-5 features from `coef_`. Why the SVM is not more robust: the margin is measured in feature
  space, and an unseen token is not in feature space at all.

**Your attack, A1 obfuscation**
- Leet speak, separators, Unicode homoglyphs (Cyrillic а е о р с х look like Latin a e o p c x).
- Unicode basics: code points, NFKC normalization (and why NFKC does *not* map Cyrillic to Latin).
- Our tokenization facts in `notes.md` Section 3: why `f.r.e.e` vanishes from the vocabulary, and
  why deleting punctuation (instead of replacing it with a space) would undo it.
- Seeded randomness with `random.Random(seed)`.

**The final UI (Day 6)**
- Streamlit basics: `st.text_area`, `st.selectbox`, `st.button`, `st.toggle`, `st.cache_resource`.
- Loading saved pipelines with `joblib` (why the normalizer must be picklable).

**Be able to answer:** Why does a large margin not protect against `cl4im`? Why do homoglyphs beat
leet against a vocabulary-based model? How does the demo show attack and defense in under a minute?

### P4: Defense techniques
**D1, normalization**
- Unicode NFKC, then a homoglyph map. Regular expressions for separated letters (`DETAILED_PLAN.md`
  Day 4 has the pattern).
- Reverse leet only into known words. Why this guard exists: `150p` and `4u` are real tokens.
- Use the full training vocabulary as "known words" (see `notes.md` Section 6).
- Making a picklable class with `__call__`.
- Limits: normalization cannot undo A2 or A3, since those use real words.

**D2, adversarial training**
- The idea: Goodfellow, Shlens & Szegedy 2015, *Explaining and Harnessing Adversarial Examples*,
  the adversarial-training section (concept only; ours is the discrete text version).
- Augment from training spam only. Use a seed different from the test seed (`AUGMENT_SEED_OFFSET`).
- Leave-one-attack-out: does the defense generalize to an attack it never saw?
- Clean cost: the defended model must lose under 2 accuracy points on clean data.
- Overfitting to known attacks, and the arms-race argument.

**Be able to answer:** Which defense helps against which attack, and why? Why can D2 against A3 be
an "unseen attack" result? How do you know there is no test leakage in D2?

### P5: Lead, architecture, attack design, final evaluation, main presenter
**Architecture**
- Every file in `src/` and how they connect. sklearn `Pipeline`, and why attacks live before the vectorizer.
- The grid: 3 models x 4 configs x 5 conditions = 60 cells per seed, 300 in total.

**Attack design**
- The threat model in full (Part A6, plus Biggio & Roli 2018).
- The specification of all three attacks and the combined attack, well enough to review each PR.
- Strength choice and why it is frozen on Day 3 (no tuning on the test set).

**Final evaluation**
- All metrics in Part A5, including the brief's extras. Timing measurement (`time.perf_counter`).
- CI and McNemar in practice (`statsmodels`). Multiple-comparison caution: many cells, so do not
  overclaim a single p-value.
- Plots: damage vs strength, before/after bars, confusion matrices.

**Paper and presentation**
- IEEE template structure. Mapping the brief's nine sections onto our paper
  (`DETAILED_PLAN.md` Section 8).
- A 5-minute talk where everyone speaks: problem, one attack succeeding live, the defense catching
  it, the numbers, the limitations.

**Be able to answer:** Any question in this file. You are the fallback for every section.

---

## Reading list

| Paper | Who | What to read |
| --- | --- | --- |
| Almeida, Gómez Hidalgo & Yamakami 2011, *Contributions to the Study of SMS Spam Filtering* | all | abstract, dataset section |
| Dalvi et al. 2004, *Adversarial Classification* | all | abstract, introduction |
| Lowd & Meek 2005, *Good Word Attacks on Statistical Spam Filters* | all (P1 in full) | abstract, introduction |
| Dietterich 1998, *Approximate Statistical Tests for Comparing Supervised Classification Learning Algorithms* | all (P5 in full) | McNemar section |
| Jin et al. 2020, *Is BERT Really Robust?* (TextFooler) | P2 | Sections 1 to 3 |
| Goodfellow, Shlens & Szegedy 2015, *Explaining and Harnessing Adversarial Examples* | P4 | adversarial training section |
| Biggio & Roli 2018, *Wild Patterns: Ten Years After the Rise of Adversarial Machine Learning* | P5 | Sections 1 to 3 |
| scikit-learn user guide: Naive Bayes, Linear Models, SVM, Text feature extraction, Model evaluation | owners of each | the relevant page |
