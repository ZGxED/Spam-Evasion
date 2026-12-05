# Self-Test

Three levels. Do them in order. Answers are hidden under **Answer**: decide yours first, then open it.
If you miss more than two in a section, reread that part of [studyGuide.md](studyGuide.md) and try again tomorrow.

- **Level 1:** the code runs and gives our numbers (10 min, everyone)
- **Level 2:** you understand the project (30 min, everyone, Part A of the study guide)
- **Level 3:** you own your part (30 min, your section only)
- **Final:** the one-minute talk (everyone, Day 7)

---

## Level 1: the code works on your machine

```bash
git pull
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -c "import nltk; nltk.download('wordnet')"
```

| Command | You should see |
| --- | --- |
| `pytest -q` | `23 passed` |
| `python scripts/baseline.py` | `train 4459 / test 1115`, NB accuracy 0.9857, LR 0.9785, SVM 0.9848 |
| `python scripts/compendium.py` | NB confusion matrix: 960 / 6 / 10 / 139; majority baseline kappa 0 |
| `python scripts/attack_checkpoint.py` | `GATE: ... -> PASS`, NB recall under A2 = 0.443 |
| `python scripts/damage_vs_strength.py` | `results/damage_vs_strength.png` (open it and look) |
| `python -m src.run_grid --seed 42` | `wrote ... (60 cells)` |
| `python scripts/build_notebook.py --execute` | `executed OK` after about 6 minutes |
| `streamlit run demo/app.py` | the UI opens; choose attack "All three": frame 2 says HAM · fooled, frame 3 (defense Both) says SPAM · caught again |

Different numbers mean a different environment: check `pip install -r requirements.txt` ran
inside `.venv`. If the problem stays, post the output in the group chat.

**Prediction exercise (the best test of understanding).** Before you run each line below, write
down what you expect, then check:

```python
from src import attacks
attacks.obfuscate(["Claim your FREE prize now"], 1.0, 1, ["claim", "free", "prize"])
attacks.obfuscate(["Claim your FREE prize now"], 0.0, 1, ["claim", "free", "prize"])
attacks.add_good_words(["WIN cash now"], 3, 7, ["gt", "home", "later", "sure", "lor", "ok"])
```

<details><summary>Answer</summary>

1. `['Cl4im your FRЕE рrize now']`: `Cl4im` is leet; the `Е` in `FRЕE` and the `р` in `рrize` are
   **Cyrillic** look-alikes (homoglyphs). They look identical but are different characters, so the
   vectorizer sees words it has never seen. `your` and `now` are not targets, so they are untouched.
2. Unchanged. Strength 0 means each target word is changed with probability 0.
3. `WIN cash now` plus 3 distinct words from the pool, never `gt` (an HTML artifact we filter out).
   Same seed and same message → same 3 words every run.
</details>

---

## Level 2: the whole project (everyone)

**Q1.** Our NB is 98.6% accurate. Why is that not impressive on this dataset?
<details><summary>Answer</summary>
86.6% of the test set is ham, so a model that always says "ham" is already 86.6% accurate, with
zero spam caught and Cohen's kappa 0. Accuracy must be read against that baseline; spam recall and
kappa (NB: 0.937) say more.
</details>

**Q2.** What happens to a word the vectorizer never saw during training? Why is this the key to A1?
<details><summary>Answer</summary>
It is ignored: it is not in the vocabulary, so it adds nothing to the feature vector. If `claim`
becomes `cl4im` or `clаim` (Cyrillic а), the model loses the evidence `claim` carried. Obfuscation
does not add ham evidence; it removes spam evidence.
</details>

**Q3.** Why does `f.r.e.e` disappear completely from the features?
<details><summary>Answer</summary>
Our preprocessing replaces punctuation with a space (the professor's "strip punctuation", decision
Q1): `f r e e`. The tokenizer keeps only tokens of 2+ characters, so the four single letters are dropped.
</details>

**Q4.** Why do we strip punctuation by replacing it with a space, and not by deleting it?
<details><summary>Answer</summary>
Deleting cost LR 3 points of spam recall (`results/decision_q1_strip_punct.csv`): it glues URLs and
prices into unique tokens (`www.getzed.co.uk` → `wwwgetzedcouk`) and destroys signals like `www`
and `uk`. Replacing with a space gives exactly the old results and complies with the brief.
</details>

**Q5.** Why does LR use `class_weight="balanced"` and `C=10`? How did we choose them without cheating?
<details><summary>Answer</summary>
With the default settings LR caught only 73% of spam in cross-validation (13% of messages are
spam, so the 0.5 threshold sends borderline spam to ham). Balanced weights fixed it (CV F1 0.838 →
0.939). We chose by 5-fold CV on the **training set only** (`results/decision_q2_cv.csv`), with the
rule "smallest C within one standard deviation of the best". The test set was never used.
</details>

**Q6.** What is the attack success rate (ASR), and how is it different from a drop in recall?
<details><summary>Answer</summary>
ASR = (spam caught before the attack AND missed after) / (spam caught before). It only counts spam
the attack actually flipped. A recall drop is the net change over all spam, including messages that
were already missed before the attack.
</details>

**Q7.** Which attack is strongest, and why does it hit Naive Bayes hardest?
<details><summary>Answer</summary>
A2 good-word insertion: NB recall 0.933 → 0.443 at 10 words, 0.027 at 20. NB adds up the
log-evidence of every word, so appending enough ham-typical words outweighs the spam words
(Lowd & Meek, 2005).
</details>

**Q8.** Why must adversarial training (D2) use only training spam, and why a different seed?
<details><summary>Answer</summary>
Using anything from the test set is leakage: the model would have seen the exam questions. The
seed offset (`AUGMENT_SEED_OFFSET`) makes sure the training copies and the test attacks do not use
the same random choices, so the defense cannot just memorize them.
</details>

**Q9.** D1+D2 brings combined-attack recall from about 0.05 back to about 0.83. Name two reasons
not to celebrate too much.
<details><summary>Answer</summary>
(1) D2 was trained on the same attacks at the same strengths it is tested on. The
leave-one-attack-out test shows it does **not** generalize: trained without A2, it does not help
against A2 at all (and makes LR worse). (2) NB pays a significant clean cost of about 1.5 accuracy
points (McNemar, Holm p = 0.025), inside our 2-point budget but real. The gain itself is not luck:
significant in 5 of 5 seeds for every model.
</details>

**Q9b.** Why does D1 normalization help against A1 but not at all against A2 and A3?
<details><summary>Answer</summary>
D1 maps character tricks back to known words (Cyrillic → Latin, `f.r.e.e` → `free`, `cl4im` →
`claim`). A2 and A3 use real, correctly spelled words, so there is nothing to undo.
</details>

**Q10.** What does McNemar compare, and why not a plain t-test on accuracy?
<details><summary>Answer</summary>
It compares two classifiers on the **same** messages using only the disagreements: b = base right
& defended wrong, c = base wrong & defended right. A t-test on two accuracies ignores that both
models saw the same messages. McNemar is the standard choice here (Dietterich, 1998).
</details>

**Q11.** Walk one grid cell, e.g. `svm / d2 / a3`, from raw text to a row in the CSV.
<details><summary>Answer</summary>
Load seed-42 split → make attacked copies of training spam (A1, A2, and A3 against a clean-trained
SVM) → train the SVM pipeline (preprocess → TF-IDF → LinearSVC) on train + copies → predict clean
test → A3 attacks the test spam by querying *this* defended SVM → predict → accuracy, precision,
recall, F1 and ASR → one row in `results/grid_seed42.csv`.
</details>

**Q12.** How does our project still answer the professor's Project 21?
<details><summary>Answer</summary>
We deliver the full Project 21 (MNB, the required preprocessing, every Section 7 table, Discussion
and Conclusion). The extension tests the brief's own Challenge, "the gap between bag-of-words and
real text features", with numbers: small text changes that a human ignores break the bag-of-words
models.
</details>

---

## Level 3: your own part

Answer out loud, without notes, then check against the code and `attackSpec.md`.

### P1: Naive Bayes + A2
1. Write the NB decision rule for one message in log form. Where do `class_log_prior_` and `feature_log_prob_` appear?
2. What would alpha = 0 do to a word never seen in spam?
3. In `add_good_words`, why filter out `gt`, `lt` and `amp`? Why must the words survive the stop-word filter?
4. Why does `_rng(seed, text)` take the text? What breaks if it only took the seed?
5. A1 at full strength only drops NB to 0.879, but SVM to 0.624. Give your explanation.

### P2: Logistic Regression + A3
1. What does a large positive `coef_` mean? Name LR's top 5 spam features from the code.
2. In `synonym_swap`, why are all candidates scored in one batch? How many queries per message?
3. Why does the attack stop early when no candidate lowers the score?
4. Why is `used` a set of word *indices*, and why do indices stay valid after a swap?
5. Why does A3 against the defended model recover least under D2? Is that fair to the defense?

### P3: Linear SVM + A1
1. What is the margin, and why does a large margin not protect against `cl4im`?
2. Name the three A1 tricks and give one example of each. Which one does strip-by-space make useless? (Careful: none; explain why.)
3. Why did we change A1's targets from `top_spam_tokens` to `top_spam_words`? Why was it allowed, and from what data was it decided?
4. Which homoglyphs must defense D1 map back? Where is the list?
5. Measure each trick alone with `obfuscate(..., trick="leet")`, etc. Which one hurts most?

### P4: Defenses
1. Why must the normalizer run before punctuation is stripped? (Look at `_Preprocessor`.)
2. Why reverse leet only when the result is a known word and the original is not? Give a token it would break otherwise.
3. Why does NB lose 1.6 points of clean accuracy under D2, while LR and SVM do not?
4. Design the leave-one-attack-out experiment: which models, which training copies, which test conditions?
5. Why are the A3 training copies made against a model trained on clean data only?

### P5: Lead
1. Answer every Level 2 question for a teammate who is stuck.
2. Explain why the strengths were frozen at the middle values and not chosen from results.
3. What is the CI formula for 5 seeds, and why 2.776?
4. Many cells × many tests: what is the risk of reporting one p < 0.05 on its own?
5. Present the project in 5 minutes with one live attack and one defense.

---

## Final: the one-minute talk (Day 7)

Each person, timer on, no notes: **"Our project in one minute"**, then **"My part in one minute"**.
Another teammate asks one follow-up question from Level 2. Pass = no "I don't know, ask X".
