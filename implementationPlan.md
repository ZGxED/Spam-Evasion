# Implementation Plan

This file supersedes the role table in `DETAILED_PLAN.md` and the "Who owns what" table in
`README.md`. Those older files use P1 to P5 with different meanings. Here **P1 to P5 follow the
team's own split** (see Section 3). The experimental design in `DETAILED_PLAN.md` (seeds, grid,
metrics, rules) still holds unless this file changes it.

Related files: [progress.md](progress.md) (status board), [notes.md](notes.md) (facts and
decisions), [studyGuide.md](studyGuide.md) (what everyone studies).

---

> **Status, 4 Dec night: all code, experiments, figures, the notebook, the UI and the paper draft
> are done** (branch `finish-all`). What is left can only be done by people: owning and explaining
> the work, the human ratings, names in the paper, the Overleaf compile, the demo recording and the
> rehearsal. The list with owners and dates is at the top of `progress.md`. Every owner must review
> and fully own their part, because the professor requires everyone to take part in the technical
> work (see `selfTest.md`). The task lists in Section 3 below are kept as the record of who owns what.

## 1. Does our project fit the professor's brief?

**Short answer: yes, but only if we also deliver everything the Project 21 template asks for.**
The professor's brief (`Prof. Look at the project.md`) is Project 21: one Multinomial NB on SMS
Spam, about 3 hours of work, with an IEEE manuscript and a notebook. Our project is a superset of
it. Its own Section 3 says *"a standard TF-IDF vectoriser misses many spam signals"* and that the
project *"introduces the gap between bag-of-words and real text features"*. Our attacks show that
gap with numbers, so the extension is well motivated and not off-topic.

The risk is the reverse: the grader opens the template and looks for every `[INSERT]` cell. If
those cells are missing, the extra research does not compensate. So **the compendium deliverable
comes first**, and the attack/defense study is built on top of it.

### 1.1 Requirement-by-requirement check

| # | Professor requires | Our status | Action | Owner |
| --- | --- | --- | --- | --- |
| 1 | Load SMS Spam Collection, 5574 x 2, 747 spam / 4827 ham | Done (`src/data.py`) | none | P1 |
| 2 | Stratified 80/20, seed 42, 4459 / 1115 | Done, tested | none | P1 |
| 3 | Lowercase | Done | none | — |
| 4 | **Strip punctuation** | Done: explicit strip-by-space in every pipeline (decision Q1) | none | P5 ✅ |
| 5 | CountVectorizer(stop_words='english', min_df=2, max_df=0.95) | Done | none | — |
| 6 | MultinomialNB(alpha=0.1, fit_prior=True) | Done | none | P1 |
| 7 | EDA: shape, class counts, average length, 5 samples | Missing | Notebook cells | P1 |
| 8 | Confusion matrix heatmap (Figure 1) | Missing | One per model | P1, P2, P3 |
| 9 | Class distribution bar chart (Figure 2) | Missing | Notebook cell | P1 |
| 10 | ROC / PR curve (Figure 3, optional) | Missing | Do it, it is cheap | P2 (all 3 models) |
| 11 | Per-class precision / recall / F1 / support / **ROC-AUC**, macro and weighted rows | Done: `metrics.per_class_table`, `scripts/compendium.py` | Model owners interpret | P5 ✅ |
| 12 | Accuracy, **macro F1, weighted F1, Cohen's Kappa** | Done: `metrics.overall_metrics` | none | P5 ✅ |
| 13 | **Training time, inference time per sample (ms)** | Done: `metrics.compendium_report` | Model owners report | P5 ✅ |
| 14 | "Best hyperparameter configuration tried" | CV on train done (`results/decision_q2_cv.csv`) | Each owner reports their model's CV table (decision Q2) | Each model owner |
| 15 | Model-specific attributes: class priors, `feature_log_prob_`, top-5 features | Missing | NB: log-prob ratio. LR/SVM: `coef_` | Each model owner |
| 16 | Compare with a trivial majority-class baseline | Numbers done (`compendium_overall.csv`): 86.6% accuracy, Kappa 0 | Interpret in Discussion (c) | P1 |
| 17 | Discussion (a) to (e), Conclusion (a) to (c) | Planned | Each owner writes theirs, P5 merges | all |
| 18 | Notebook `Project_21_<Surname>.ipynb` | Planned as `notebooks/main.ipynb` | Name it `notebooks/Project_21_<Surname>.ipynb` | P5 |
| 19 | IEEE manuscript, no `[INSERT]` left | Planned | `paper/` | P5 merges |
| 20 | Challenge: "hand-crafted features or pure TF-IDF?" | Not decided | Decision Q3 in `notes.md`: pure bag-of-words in the main grid, discussed explicitly. Hand-crafted features are a stretch | P5 |

### 1.2 The punctuation finding (decide on Day 1)

"Strip punctuation" can mean replacing punctuation with a space or deleting it. Measured on all
5 seeds (full tables in `notes.md` Section 3):

- **By space:** results identical to our current pipeline. Separator attacks (`f.r.e.e`) still work.
- **By delete:** undoes separator attacks, but costs LR 3 points of clean spam recall, because it
  glues URLs and prices into unique tokens.

**Recommended (Q1):** strip by space in the base pipeline. It complies with the brief, changes no
numbers, and keeps the base model honest. "Delete, but only if the result is a known word" is
exactly the collapse step of defense D1, so this becomes a nice point in the paper: the naive
version of the defense hurts clean accuracy, the vocabulary-checked version should not.

### 1.3 Where the plan is weaker than it should be

1. **LR clean spam recall is 83.9%** (SVM 89.9%, NB 93.3%), below the plan's 95% target. Train-only
   CV shows the fix: LR with C=10 and `class_weight="balanced"` reaches CV F1 0.939 versus 0.838
   (decision Q2, evidence in `notes.md` 3.1). Fix it before any attack result exists.
2. **Duplicates leak.** 403 duplicate rows; 135 test messages (33 spam) appear verbatim in
   train. This inflates clean accuracy. Run the de-duplicated check on seed 42 (moved up from
   stretch to required, owner P1).
3. **D2 currently trains on A1 and A2 only** (`src/run_grid.py:640`). Add A3, or label D2-vs-A3
   as "unseen attack" everywhere.
4. **D1 gets a 210-word vocabulary** (`src/run_grid.py:637`), not the training vocabulary
   (3,349 words). Pass the fitted training vocabulary, or collapse and reverse-leet will almost
   never fire.
5. `requirements.txt` is unpinned. Pin it (`pip freeze`) before anyone produces final numbers.

---

## 2. Is the team split good?

The split we agreed on:

1. Multinomial Naive Bayes model
2. Logistic Regression
3. Linear SVM
4. Defense techniques
5. Main presenter, attack techniques, main architecture, final evaluation

**What is good about it:**

- It meets the professor's rule that everyone works on the technical part. Each person owns a
  model or a method they can explain and defend in Q&A.
- The three model owners map directly to the template: each produces a full Section 7
  (confusion matrix, per-class metrics, Kappa, AUC, timing, top-5 features) for their model.
- One person owns the integration, so the 60-cell grid and the paper don't fall between chairs.

**What is wrong with it as written:**

- **P5 is overloaded and is a single point of failure.** Three attack implementations, the grid
  runner, 5-seed statistics, McNemar, the paper merge and the presentation is more than half the
  project's work. Day 2 (attacks) and Day 5 (statistics) would both block on one person.
- **P1 to P3 have little to build.** The three models already exist and train in under a second.
  "Owning a model" alone is about one day of work, and the brief is a 3-hour exercise.
- **P4 is fine** (D1 plus D2 is a full workload).

**Decided (4 Dec): keep the five headings, and move one attack to each model owner.** Each
attack has a natural home on one model, which gives the model owners a technical build and a
story:

| Person | Owns (headline) | Also builds | Why this attack fits this model |
| --- | --- | --- | --- |
| **P1** | Multinomial NB + the compendium baseline | **A2 good-word insertion**, EDA, majority baseline, duplicate check | Good-word attacks were first shown against Naive Bayes spam filters (Lowd & Meek, 2005). NB adds log-probabilities word by word, so ham words directly cancel spam words |
| **P2** | Logistic Regression | **A3 synonym swap**, ROC/PR curves for all models | A3 queries the score. LR's `coef_` also gives white-box targets, so P2 can compare black-box and white-box attacks |
| **P3** | Linear SVM | **A1 obfuscation**, the final UI (built at the end) and recording | The SVM is the strongest baseline on accuracy. A1 tests whether a large margin helps against unseen tokens (it should not) |
| **P4** | Defenses | D1 normalization, D2 adversarial training, leave-one-attack-out | unchanged |
| **P5** | Lead: architecture, attack design, final evaluation, presenter | metrics extension, config freeze, combined attack, grid, 5 seeds, CI, McNemar, notebook, paper merge | P5 owns the **attack threat model and specification** (what an attacker may change, the strengths, the combined attack) and reviews all three attack PRs |

P5 still "owns attacks" as the designer and reviewer. The code is spread across three people, so
Day 2 does not block on one person.


---

## 3. Work breakdown per person

The interfaces are fixed in `src/` (see `DETAILED_PLAN.md` Section 3). Everything works on raw
text before the vectorizer. Attacked training data comes only from training spam.

### P1: Multinomial Naive Bayes (+ A2, EDA, compendium baseline)
- [ ] EDA cells: shape, class counts, average words, 5 samples, class-distribution chart (Fig 2)
- [ ] Full compendium Section 7 for NB: split table, confusion matrix, per-class table with AUC,
      overall metrics, timing (uses P5's `metrics.compendium_report`)
- [ ] Majority-class `DummyClassifier` row
- [ ] Inspect `class_log_prior_` and `feature_log_prob_`. Top-5 spam features by log-prob ratio
- [ ] Report the alpha CV table from `results/decision_q2_cv.csv` and explain it (alpha stays 0.1)
- [x] `attacks.add_good_words` (A2): implemented 4 Dec. **P1 must review it, own it and be able to explain every line** (`attackSpec.md`)
- [ ] De-duplicated sensitivity run on seed 42
- [ ] Paper: Dataset, Preprocessing, NB model, A2

### P2: Logistic Regression (+ A3, curves)
- [ ] Full compendium Section 7 for LR
- [ ] Top-5 features from `coef_`
- [ ] Report the LR CV table from `results/decision_q2_cv.csv` and explain why balanced weights fix recall
- [x] `attacks.synonym_swap` (A3): implemented 4 Dec (about 190 queries per message). **P2 must
      review it, own it and be able to explain every line** (`attackSpec.md`)
- [ ] White-box variant (optional): targets = the largest positive `coef_` tokens
- [ ] ROC and PR curves for all three models, clean versus attacked (Fig 3)
- [ ] Paper: LR model, A3

### P3: Linear SVM (+ A1, final UI)
- [ ] Full compendium Section 7 for SVM (AUC from `decision_function`, no `predict_proba`)
- [ ] Top-5 features from `coef_`. Explain margin and support vectors in the discussion
- [ ] Report the SVM CV table from `results/decision_q2_cv.csv`
- [x] `attacks.obfuscate` (A1): implemented 4 Dec. **P3 must review it, own it and be able to explain
      every line** (`attackSpec.md`). Still to do: measure each trick separately (`trick=` argument)
- [ ] **Final UI, built on Day 6 (decided 4 Dec: not before).** A simple app that shows everything:
      type a message, see each model's score, apply each attack, switch the defenses on, and browse
      the result tables and figures from `results/`. Streamlit is the default choice
- [ ] 2 to 3 minute recording of the UI `demo/demo.mp4`
- [ ] Paper: SVM model, A1

### P4: Defenses
- [ ] `defenses.make_normalizer(vocab)`: picklable class. NFKC, homoglyph map, collapse
      separators, reverse leet only into known words, squeeze repeats
- [ ] Fix the vocabulary passed in `run_grid.py` (use the fitted training vocabulary)
- [x] D2: augments with A1, A2 and A3 (A3 copies made against a clean-train model). Done 4 Dec
- [ ] Explain NB's clean cost under D2 (accuracy 0.986 → 0.970, see `notes.md` Section 6)
- [ ] Leave-one-attack-out: train on two attacks, test on the third
- [ ] Clean-cost check (must be under 2 accuracy points)
- [ ] Paper: Defenses, the defense trade-offs part of the Discussion

### P5: Lead, architecture, attack design, final evaluation, presenter
- [ ] Day 1: extend `metrics.py` (macro/weighted F1, Kappa, ROC-AUC per class, timing) plus
      `compendium_report(...)` that returns the template's tables. Add strip-by-space and the Q2
      hyperparameters to the base pipeline. Pin `requirements.txt`
- [x] Attack specification: `attackSpec.md` (threat model, contract, checkpoint result)
- [x] `src/config.py` strengths frozen (pre-registered middle settings)
- [ ] Grid: seed 42 (60 cells), then seeds 42, 1, 2, 3, 4. Write `results/summary_ci.csv`
      and `results/mcnemar.csv`
- [ ] Plots: damage vs strength, before/after bars, confusion matrices `results/cm_*.png`
- [ ] Notebook `notebooks/Project_21_<Surname>.ipynb` runs top to bottom
- [ ] Paper: abstract, intro, results, discussion merge, conclusion. Lead presenter

### Shared
- [ ] Human evaluation (Day 5), rotating: P1 rates P2's A3 samples, P2 rates P3's A1 samples,
      P3 rates P1's A2 samples. 10 per attack, scale 1 to 3, in `human_eval/sheet.csv`
- [ ] Everyone reviews one other person's paper section and one PR

---

## 4. Schedule

**Update 5 Dec: only two days remain (submit at the end of Sun 6 Dec); the day plan below is history. The current plan is `teamManual.md` Section 2.** Originally: official deadline Mon 14 Dec 2026, internal Thu 10 Dec. Everything is planned
to finish by Day 7. Fri 11 to Sun 13 is buffer for slipped work only: nothing new is planned there.
Daily 15-minute standup, evening push.

| Day | Date | Goal | Gate (must be true at night) |
| --- | --- | --- | --- |
| 1 | Fri 4 Dec | Everyone studies the common part of `studyGuide.md`. Decisions Q1 to Q5 made. P5 extends metrics and preprocessing. Attack owners start | `pytest` green; baselines re-run with Q1 and Q2 applied |
| 2 | Sat 5 Dec | All three attacks implemented. Compendium Section 7 done for all 3 models (clean) | **Checkpoint:** 10 attacked samples per attack read OK, and NB recall drops at least 10 points under one attack |
| 3 | Sun 6 Dec | Strengths frozen in `config.py`. Base grid seed 42. Damage-vs-strength plot. D2 drafted | `results/grid_seed42_base.csv`, `results/damage_vs_strength.png` |
| 4 | Mon 7 Dec | D1 and D2 done. Full 60-cell grid for seed 42. Leave-one-attack-out. Everyone writes a section skeleton | `results/grid_seed42.csv` has 60 rows |
| 5 | Tue 8 Dec | 5 seeds, CI, McNemar. Human eval. Notebook assembled. Save fitted models with `joblib` for the UI | `summary_ci.csv`, `mcnemar.csv`, `human_eval/sheet.csv` |
| 6 | Wed 9 Dec | Paper written from `results/`. **Final UI built** (P3, P5 helps) and recorded. Final figures | Full draft, no `[INSERT]` left |
| 7 | Thu 10 Dec | Fresh-clone test by a non-author. Fixes. Rehearse twice (everyone speaks). Stretch | Definition of done (below) all ticked. **Internal deadline** |
| buffer | Fri 11 to Sun 13 Dec | Only work that slipped. Final proofread. One last rehearsal | Submission package ready by Sun 13 night |
| submit | Mon 14 Dec | Submit | — |

### 4.1 Protecting the deadline

The buffer is there for surprises, not for starting late. To make sure we don't rely on it:

1. **A submittable version exists by Day 2 (Sat 5 Dec).** The compendium Project 21 deliverable
   (NB, every `[INSERT]` filled) is small. Once it's done we can never hand in nothing. Everything
   after that improves a submission that already exists.
2. **Tiered scope.** If we fall behind, cut from the bottom of this list, never the top:
   - Tier 1 (must have): compendium tables for 3 models, 3 attacks, D1, seed 42 grid, paper, notebook
   - Tier 2 (should have): D2, 5 seeds with CI, McNemar, human evaluation, final UI
   - Tier 3 (nice to have): leave-one-attack-out, white-box A3, hand-crafted features, SpamAssassin
3. **Gates are checked every night by P5** and recorded in `progress.md`. A missed gate is
   discussed at the next standup, and the person gets a pair partner that same day. Nobody
   "catches up alone at the end".
4. **A task with no PR after its due day is reassigned.** It is not a punishment, it is how a
   5-person team meets a deadline.
5. **Small PRs, merged daily.** Work that only exists on someone's laptop does not count in `progress.md`.

---

## 5. Definition of done

- [x] Every `[INSERT]` in the professor's template is filled for NB, and the same tables exist for LR and SVM
- [x] All three attacks, both defenses and all three models appear in the final table
- [x] 5 seeds with 95% CI. McNemar tests reported (Holm-corrected)
- [ ] Human meaning check done and reported (sheet ready; **people must rate it**)
- [x] Duplicate-leakage check reported
- [x] Every number in the paper comes from a file in `results/` (`scripts/paper_numbers.py`)
- [ ] A non-author runs the notebook from a fresh clone and gets the same tables (the notebook runs top to bottom; the person test is still to do)
- [x] The final UI works live · [ ] a recording exists as backup
- [ ] Every member can explain every part of the project in one minute (`selfTest.md`)
