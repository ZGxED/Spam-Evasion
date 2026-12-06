# Team Manual

One file for the last week: **how to run everything, the study plan, how to test every part, what
to discuss with the professor, and the questions we must answer well.**

Deeper material: [studyGuide.md](studyGuide.md) (what to study), [selfTest.md](selfTest.md)
(quiz with hidden answers), [notes.md](notes.md) (decisions Q1–Q9 and findings),
[attackSpec.md](attackSpec.md) (threat model). Status and owners: [progress.md](progress.md).

**Who is who:** P1 Omar Hamdy (Naive Bayes, A2) · P2 Yahya Kahilo (Logistic Regression, A3) · P3 Abdullah Zain (Linear SVM, A1, UI) · P4 Kareem Atif (defenses) · P5 Mohammed Saeed (lead, evaluation, presenter).

Contents
1. [How to run it](#1-how-to-run-it)
2. [Two-day plan](#2-two-day-plan-day-1--sat-5-dec-day-2--sun-6-dec)
3. [Test manual: how to test anything](#3-test-manual-how-to-test-anything)
4. [What we discuss with the professor](#4-what-we-discuss-with-the-professor)
5. [Expected questions, and the answers that win](#5-expected-questions-and-the-answers-that-win)

---

## 1. How to run it

### 1.1 Setup (once, about 5 minutes)

```bash
git clone https://github.com/ZGxED/Spam-Evasion.git
cd Spam-Evasion
git checkout finish-all            # until it is merged into main
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -c "import nltk; nltk.download('wordnet')"
pytest -q                          # must print: 23 passed
```

Python 3.11 or newer. If `pytest` prints anything other than `23 passed`, stop and post the output
in the group chat. Do not continue with a broken environment.

### 1.2 The four things you can run

| What | Command | Time | Output |
| --- | --- | --- | --- |
| **The UI** (for the demo) | `streamlit run demo/app.py` | opens in the browser; first model load a few seconds | interactive page |
| **The notebook** (the course deliverable) | `python scripts/build_notebook.py --execute` | about 6 min | `notebooks/Project_21_SpamEvasion.ipynb` with all outputs |
| **Open the notebook yourself** | `jupyter notebook notebooks/Project_21_SpamEvasion.ipynb` | — | run cells top to bottom |
| **Everything, step by step** | the commands in 1.3 | about 8 min in total | every file in `results/` |

### 1.3 Every experiment, step by step

Each script writes into `results/` and prints a short summary. They are independent except where noted.

| # | Command | Produces | Owner |
| --- | --- | --- | --- |
| 1 | `python scripts/baseline.py` | split check, 3 clean baselines | P5 |
| 2 | `python scripts/compendium.py` | the template's Section 7 tables, EDA, top-5 features, NB priors | P1 |
| 3 | `python scripts/attack_checkpoint.py` | attack gate (PASS), 10 readable samples per attack, A3 query cost | P5 |
| 4 | `python scripts/damage_vs_strength.py` | damage vs attack strength (figure + CSV) | P5 |
| 5 | `python -m src.run_grid --all` | 3 models × 4 defenses × 5 conditions × 5 seeds, plus predictions | P5 |
| 6 | `python -m src.run_grid --seed 42 --dedup` | the same grid without duplicate messages | P1 |
| 7 | `python scripts/stats_ci.py` (needs 5) | 95% CIs, clean cost, McNemar + Holm | P5 |
| 8 | `python scripts/extra_experiments.py` | leave-one-attack-out, A1 per trick | P4, P3 |
| 9 | `python scripts/figures.py` (needs 5) | confusion matrices, ROC/PR, class distribution, before/after | P2, P5 |
| 10 | `python scripts/human_eval.py summary` | human-rating summary (only after people rate the sheet) | P1–P4 |
| 11 | `python scripts/paper_numbers.py` (needs 7–10) | `paper/generated/` numbers and tables, `paper/figures/` | P5 |

### 1.4 The paper and the slides

- **Paper:** run step 11, zip the `paper/` folder, upload it to Overleaf (*New Project → Upload
  Project*), compiler pdfLaTeX, main file `main.tex`. Details: [paper/README.md](paper/README.md).
- **Slides:** https://claude.ai/artifact/9JmgJf2yajp7p8a1QzwM82 (10 slides; the speaker notes say
  who speaks and what to say). Download as PowerPoint or PDF from the share menu.

### 1.5 The demo script (P3, 60 seconds)

1. Before the talk: start `streamlit run demo/app.py` (or open the deployed app), and click once so the models load.
2. Tab **Replay**, message **Prize jackpot**, model **Naive Bayes**, defense **Both** (the default),
   attack **No attack**. Frame 1 shows the marker far right of the yellow line: **SPAM**.
3. Click attack **All three**. The changed words are circled; frame 2 slides the marker across the
   line: **HAM · fooled**. Point at the blue bars: the added chat words pulled it over.
4. Frame 3 at the same time: **SPAM · caught again**. Its text says which disguised words
   Normalize restored.
5. If anything fails, play `demo/demo.mp4`. Never debug live.

---

## 2. Two-day plan (Day 1 = Sat 5 Dec, Day 2 = Sun 6 Dec)

All the code, results, notebook, UI, paper and slides already exist. These two days are only for
**owning the work, filling the human-only gaps, and rehearsing.** About 5–6 hours each day.
If your dates are different, keep the order and shift the days.

### Day 1: own it (everyone, about 6 hours)

| Time | Everyone | Who | Done when |
| --- | --- | --- | --- |
| 1st hour | Setup on your own laptop (1.1) | all | `23 passed` |
| 2nd hour | Read your own files in `src/` and your scripts line by line; run them (table 1.3) | all | you can explain your code without reading it |
| 30 min | **Rate your 10 rows** of `human_eval/sheet.csv` (scores 1–3, read the top of `scripts/human_eval.py`) | P1 (A3), P2 (A1), P3 (A2), P4 (combined) | no empty `score` in your rows |
| 2 hours | Learn Section 5 of this file: the general questions (5.1, 5.6) and your own subsection | all | you can answer them out loud |
| 1 hour | selfTest Level 3, your part only, out loud | all | at most one miss |
| in parallel | Fill names, department, emails in `paper/main.tex` and the slide cover; rename the notebook | P5 | no `[...]` left |
| in parallel | Record the 2–3 minute demo video `demo/demo.mp4` (1.5) | P3 | file exists |
| evening | P5 runs `python scripts/human_eval.py summary` then `python scripts/paper_numbers.py` and commits | P5 | the paper no longer shows **[pending]** |

### Day 2: polish, rehearse, submit (everyone, about 5 hours)

| Time | Everyone | Who | Done when |
| --- | --- | --- | --- |
| 1st hour | Compile the paper on Overleaf; each person reads **their own section** (table in `paper/README.md`) and sends fixes to P5 | all | everyone signs off |
| 1 hour | Rehearsal 1 with slides and live demo on the presenting laptop; time it | all | under 5:30 |
| 1 hour | Mock Q&A: each person asks two questions from Section 5 to someone else, especially 5.6 | all | nobody says "ask X" |
| 30 min | Rehearsal 2 | all | smooth, on time |
| 30 min | One-minute talk each: "our project" and "my part" | all | passed |
| last hour | Merge `finish-all` into `main`, final `pytest -q`, submit the paper PDF + notebook | P5 | **submitted** |

### Cut if you run out of time (in this order)

1. The "break it on purpose" exercises (3.5).
2. The fresh-clone test (3.4): already done once on 4 Dec, with identical results.
3. Rehearsal 2 (keep the mock Q&A: it matters more).
4. Never cut: the human ratings, the names in the paper, owning your part, one rehearsal.

### What each person must master (short form)

| Person | Must explain without notes |
| --- | --- |
| **P1** NB + A2 | NB in log form; what alpha does; why good words hit NB hardest; the priors 0.866 / 0.134; EDA numbers; the duplicate check |
| **P2** LR + A3 | what a coefficient means; why `class_weight=balanced` and C=10 (CV on training data only); greedy black-box synonym search, about 188 queries; ROC vs PR curves |
| **P3** SVM + A1 | margin and hinge loss; why unknown tokens are ignored; the three tricks and which hurts most (separators); the UI and the demo |
| **P4** Defenses | the normalizer's vocabulary guard; adversarial training without leakage; leave-one-attack-out; NB's clean cost |
| **P5** Lead | the whole pipeline end to end; frozen strengths; 5 seeds and the CI formula; McNemar + Holm; every number on the slides |

---

## 3. Test manual: how to test anything

Four layers: **automated tests**, **each script against expected output**, **manual UI checks**,
**reproducibility**. Then a few "break it on purpose" checks that prove you understand the code.

### 3.1 Automated tests (`pytest -q`, 10 seconds)

| Test | What it proves | Owner |
| --- | --- | --- |
| `test_split_matches_compendium` | the split is exactly 4,459 / 1,115 as the brief says | P1 |
| `test_split_is_reproducible` | the same seed gives the same split | P1 |
| `test_asr_hand_example` | attack success rate matches a hand calculation | P5 |
| `test_classification_metrics_hand_example` | precision / recall / F1 match a hand calculation | P5 |
| `test_clean_cost` | clean cost sign and size are right | P4 |
| `test_models_fit_and_score[nb/lr/svm]` | each model trains, predicts and gives a spam score | P1, P2, P3 |
| `test_token_lists_sane` | top spam / ham token lists come from training data and make sense | P1 |
| `test_strip_punct_by_space` | punctuation is replaced by a space (decision Q1) | P5 |
| `test_normalizer_runs_before_punctuation_is_stripped` | D1 sees `f.r.e.e` before the dots disappear | P4 |
| `test_model_with_preprocessor_is_picklable` | models can be saved (the UI caches them) | P5 |
| `test_overall_metrics_hand_example` | macro/weighted F1 and kappa match a hand calculation | P5 |
| `test_compendium_report_shapes` | the Section 7 tables have the right rows and columns | P5 |
| `test_obfuscate_strength_bounds_and_determinism` | A1 with strength 0 changes nothing; same seed → same output | P3 |
| `test_obfuscate_each_trick` | leet, separator and homoglyph each work alone | P3 |
| `test_add_good_words` | A2 adds exactly k distinct words, never `gt`/`lt`/`amp` | P1 |
| `test_synonym_swap_lowers_score_within_budget` | A3 never raises the score and never exceeds its swap budget | P2 |
| `test_a1_targets_are_frequent_spam_words` | A1's targets are real words frequent in training spam | P3 |
| `test_normalizer_undoes_each_a1_trick_and_keeps_sms_tokens` | D1 reverses every trick but leaves `150p`, `2nite` alone | P4 |
| `test_normalizer_inverts_every_attack_homoglyph` | every Cyrillic letter A1 uses is mapped back | P4 |
| `test_dedup_split_has_no_overlap` | the duplicate-free split shares no message between train and test | P1 |
| `test_app_runs_and_attack_flips_the_verdict` | the UI starts; the combined attack turns SPAM into HAM | P3 |

Run one test: `pytest -q tests/test_core.py::test_add_good_words`. Run with names: `pytest -v`.

### 3.2 Each script against its expected output

Run each command and compare. Different numbers mean a different environment (check that
`pip install` ran inside `.venv`).

| Command | You must see |
| --- | --- |
| `python scripts/baseline.py` | `train 4459 / test 1115`; accuracy NB 0.9857, LR 0.9785, SVM 0.9848 |
| `python scripts/compendium.py` | NB confusion matrix 960 / 6 / 10 / 139; majority baseline accuracy 0.8664, kappa 0 |
| `python scripts/attack_checkpoint.py` | `GATE: largest NB recall drop = 82.6 points -> PASS`; NB recall under A2 0.443 |
| `python -m src.run_grid --seed 42` | `wrote ... (60 cells)` |
| `python scripts/stats_ci.py` | NB combined-attack recall 0.090 (no defense) and 0.809 (D1 + D2) in `results/summary_ci.csv` |
| `python scripts/extra_experiments.py` | `results/loao_seed42.csv`: LR under A2, D2 without A2 = 0.450 |
| `python scripts/figures.py` | 6 PNG files in `results/`; open each one and look at it |
| `python scripts/human_eval.py summary` | before rating: `40 of 40 rows are not rated yet` |
| `python scripts/build_notebook.py --execute` | `executed OK` |

### 3.3 Manual UI checklist (`streamlit run demo/app.py`)

Tick each one. Any failure goes to P3.

- [ ] Navy title bar; tabs Replay, Results, About; controls on the left, three frames on the right.
- [ ] Prize jackpot, Naive Bayes, No attack: frame 1 **SPAM · caught**; the marker is right of the yellow line.
- [ ] All three attacks: changed words circled in the message; frame 2 **HAM · fooled**; frame 3 (defense Both) **SPAM · caught again**.
- [ ] Disguise only, defense Normalize: frame 3 says which words were turned back.
- [ ] Defense None: frame 3 shows the dashed "No defense selected" box.
- [ ] Lunch plans (real chat): **HAM** in every frame. If one says SPAM, write it down: it is a false positive worth a sentence in the Discussion.
- [ ] Switch to Logistic Regression and Linear SVM: frames update, no red error box.
- [ ] Each frame's "Biggest pushes" bars: orange to the right (spam), blue to the left (chat).
- [ ] Results tab: the recall chart, five findings, and every expander opens without an error.
- [ ] Phone width (or a narrow window): frames stack in one column and nothing is cut off.

### 3.4 Reproducibility (optional: already done once; someone who did not write the code)

```bash
cd /tmp && git clone https://github.com/ZGxED/Spam-Evasion.git fresh && cd fresh
git checkout finish-all
python -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt
python -c "import nltk; nltk.download('wordnet')"
pytest -q
python -m src.run_grid --seed 42
git diff --stat results/grid_seed42.csv     # must print nothing: identical results
```

Empty `git diff` means the results are byte-for-byte reproducible. Timing columns in
`compendium_overall.csv` always differ; that is expected.

### 3.5 Break it on purpose (understanding tests, 5 minutes each)

Do these on a scratch branch and throw the change away afterwards (`git checkout .`).

| Change | Predict first, then run | What you should learn |
| --- | --- | --- |
| In `src/config.py`, set `MAIN["a2"] = 0` | `run_grid --seed 42`: A2 rows equal clean | A2's damage comes only from the added words |
| In `src/defenses.py`, empty `HOMOGLYPH_MAP` | `pytest`: the homoglyph test fails; D1 no longer fixes A1 homoglyphs | why the map exists |
| In `src/models.py`, delete instead of space in `strip_punct` | LR recall drops by about 3 points | decision Q1 |
| In `src/config.py`, LR `class_weight=None, C=1` | LR clean recall falls to about 0.84 | decision Q2 |
| In `src/config.py`, `TEST_SIZE = 0.3` | `test_split_matches_compendium` fails | tests protect the brief's requirements |

---

## 4. What we discuss with the professor

### 4.1 Our one-paragraph pitch

> We built Project 21 exactly as specified (Multinomial NB, the required preprocessing, every
> Section 7 table) and added Logistic Regression and a linear SVM for comparison. Then we took the
> brief's own Challenge, "the gap between bag-of-words and real text features", and measured it:
> three readable attacks drop spam recall from about 0.93 to under 0.10. Two defenses bring it back
> to about 0.83, with 5 seeds, confidence intervals and McNemar tests. We also report where the
> defense fails: it does not transfer to an attack it has not seen.

### 4.2 Where we deviate from the brief, and why (say it before they ask)

| Brief says | We did | Why (one sentence) |
| --- | --- | --- |
| `pd.read_csv(..., sep='\t')` gives 5,574 rows | It gives **5,572**; we add `quoting=csv.QUOTE_NONE` | Quote characters merge lines; the notebook shows both results side by side |
| `fit_prior=true` | `fit_prior=True` | Lower-case `true` is a Python error; we treat it as a typo |
| Only Multinomial NB | NB **plus** LR and linear SVM | The attacks hit models differently; comparing three makes the finding general. NB stays the main model |
| "Strip punctuation" | Replace punctuation with a space, not delete it | Deleting glues URLs and prices into one token and costs LR 3 recall points (`results/decision_q1_strip_punct.csv`); spacing gives the same results as no stripping |
| `alpha=0.1` | Kept 0.1 | It is the brief's value; CV shows 0.1–1.0 are within one standard deviation (F1 0.927 vs 0.932), so no reason to change it |
| Accuracy-led evaluation | We lead with spam recall | 86.6% accuracy comes free from always saying "ham" |
| Hand-crafted features (the Challenge) | Not in the main grid; discussed in the paper | Our extension answers the same Challenge with an experiment; caps/`!`/URL features are future work |
| ~3 hours of effort | About a week, 5 people | The extension, not the base project, is where the extra effort went |

### 4.3 Questions to ask the professor (send them on Day 1)

1. Is the extension acceptable as part of Project 21, or must the base project be graded separately?
2. One notebook for the team: which surname goes into `Project_21_<Surname>.ipynb`?
3. Paper length and template: is IEEE conference format with about 6 pages fine?
4. Presentation: how long, and is a live demo welcome?
5. Is a small human evaluation (4 raters, 40 messages) enough, or should we report it as preliminary?
6. Grading of "everyone in the technical part": is the ownership table in `README.md` the evidence you want?

---

## 5. Expected questions, and the answers that win

The professor will test (a) the basics, (b) whether each person owns their part, and (c) whether we
understand our own limits. **The best project is the one whose team answers (c) before being asked.**
Short answers here; longer ones in `selfTest.md`.

### 5.1 Basics (anyone may be asked)

**Why is 98.6% accuracy not impressive?** Always saying "ham" gives 86.6%. Look at spam recall
(0.93) and Cohen's kappa (0.937).

**Why stratify the split?** Spam is only 13.4%. Stratifying keeps that share in both sets, so
the test set is representative.

**Why fit the vectorizer on training data only?** Fitting on all data leaks test words and their
document frequencies into training: the test set is no longer unseen.

**CountVectorizer or TF-IDF?** NB uses counts, because its model is about word counts. LR and SVM use
TF-IDF, which down-weights common words and normalizes length; it suits linear models better.

**What is the vocabulary size?** 3,348 words for NB on seed 42 (after stop words, `min_df=2`, `max_df=0.95`).

**What are the top spam words?** NB: claim, prize, 150p, tone, 18. LR: uk, txt, mobile, 150p,
claim. Top ham words: gt, lt (HTML leftovers in the data), da, lor, later.

**How many duplicates are there, and do they matter?** 403 (7.2%). With duplicates removed, clean recall drops
2–4 points, but every conclusion holds (`results/grid_seed42_dedup.csv`).

### 5.2 Models (P1, P2, P3)

**P1: How does NB decide?** It compares log P(spam) + Σ log P(word | spam) with the same sum for
ham, and picks the larger. alpha=0.1 smoothing keeps an unseen word from giving probability zero.

**P1: Why does A2 hit NB hardest?** NB adds evidence word by word with no limit, so ten ham-typical
words outweigh a few spam words. Recall falls from 0.929 to 0.379.

**P2: Why `class_weight="balanced"` and C=10?** With the defaults, cross-validation recall was only
0.729: the rare class gets pushed to ham. Balanced weights and C=10 give 0.923. Chosen by 5-fold
CV on the training set only.

**P2: ROC or PR curve for this data?** PR. With 13% positives, ROC can look excellent while
precision is poor; PR shows the spam class directly.

**P3: Does a large SVM margin give robustness?** Not against these attacks. The margin is in feature
space; `cl4im` is simply a different token, so it removes a feature instead of moving the point
slightly. The SVM is actually the most fragile under A1 (0.812) and A3 (0.705).

**P3: Which A1 trick hurts most?** Separators (`t.e.x.t`): SVM recall 0.617 at full strength. Once
punctuation is stripped, they leave only single letters, which the tokenizer drops.

### 5.3 Attacks (P5, and each owner)

**Are the attacks realistic?** Yes, all three are documented spam tricks (leet and homoglyphs in
real spam; good-word attacks, Lowd & Meek 2005; synonym attacks, TextFooler-style). They change
only spam, keep the text readable (human check), and A3 needs only black-box scores.

**Did you tune attack strengths to look dramatic?** No. Strengths were frozen at the middle values
(A1 60%, A2 10 words, A3 2 swaps) before the main runs. The damage-vs-strength figure shows the
full sweep.

**How do you know the meaning is preserved?** Human evaluation: 40 attacked messages, each rated by
someone who did not write that attack. *(Fill in the percentage after the ratings.)* We also show
10 raw samples per attack in the paper.

**Why is the combined attack so much stronger than each alone?** The attacks complement each other:
A1 removes spam evidence, A3 swaps out what A1 missed, A2 adds ham evidence. Their effects stack.

### 5.4 Defenses (P4)

**Why not simply retrain on more data?** That is D2, and it works for the attacks it sees, but
leave-one-attack-out shows it does not carry over to new ones (LR under A2: 0.611 → 0.450).

**Couldn't the normalizer break normal messages?** It only rewrites a token when the result is a
known training word and the token itself is not. `150p` and `2nite` are untouched (tested).
Clean cost of D1: zero.

**Why does NB lose 1.5 accuracy points with D2?** The spam copies made with A2 are full of ham
words labelled spam, so NB learns that those words also indicate spam, and flags some real ham.
LR and SVM weigh features jointly and lose nothing.

**Is there leakage in adversarial training?** No. Copies are made only from training spam, with a
different random seed from the test attacks. A3's training copies are made against a model trained
on clean data.

### 5.5 Statistics (P5)

**Why 5 seeds?** One split can be lucky. Five different stratified splits give a mean and a 95%
confidence interval: mean ± 2.776 × sd / √5 (t with 4 degrees of freedom).

**Why McNemar and not a t-test?** Both models classify the same messages. McNemar uses only the
disagreements (b vs c), which is the right paired test for classifiers (Dietterich 1998).

**You ran many tests. Couldn't some be significant by luck?** Yes, so we applied the Holm correction over
all 45 seed-42 comparisons, and the defense gains are significant in each of the 5 seeds separately.

### 5.6 The questions that separate a good project from the best (everyone)

**What is the weakest part of your work?** The defenses are evaluated against attacks we designed.
A real attacker would adapt to the normalizer (other Unicode look-alikes, new tricks). We tested
the transfer question with leave-one-attack-out, and the answer is negative.

**Would deep learning or an LLM solve this?** Partly. Subword models see `cl4im` as similar to `claim`,
so A1 hurts less. But word-level synonym and good-word attacks are known to fool transformers too
(TextFooler). This is exactly the "move to embeddings" the brief mentions.

**What would you do with one more month?** (1) An adaptive attacker that knows the defense.
(2) Character n-gram features, which resist obfuscation without a hand-made map. (3) The brief's
hand-crafted features (caps, `!`, URLs) and a test of whether they survive A1/A2. (4) A larger
human study.

**What did you learn that surprised you?** NB is the most robust model to obfuscation (it still sees
numbers, short codes and other spam words) but the most fragile to good words. Robustness depends
on the attack, not on the model alone. And under attack, NB's ROC-AUC drops to 0.305: worse than
guessing, because attacked spam looks more legitimate than real ham.

**Who did what?** Point to the owner table in `README.md`, then each person answers in one minute
about their own part. This is the moment the "everyone in the technical part" requirement is graded.
