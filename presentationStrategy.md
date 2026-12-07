# Presentation and Discussion Strategy

Step 1 of 2: the structure, the priorities and the reasons. Step 2 (next) is the word-for-word
script per person, written into the slides' speaker notes.

**Slot:** Monday, last group, 6:30–6:45 pm, about 10–15 minutes for talk *and* discussion.
**Slides:** `presentation/` (main deck plus Omar's and Yahya's decks).
**Team:** P1 Omar Hamdy · P2 Yahya Kahilo · P3 Abdullah Zain · P4 Kareem Atif · P5 Mohammed Saeed.

---

## 1. What the professor is grading

These come from the brief (`Prof. Look at the project.md`) and from what a professor needs to see in
15 minutes:

1. **Did you do Project 21 properly?** Multinomial NB, the required preprocessing, the 80/20
   stratified split, the evaluation tables. This is the assignment; the extension is extra.
2. **Does everyone understand the technical part?** The brief says everyone must take part in it.
   He will check by asking individuals, not the presenter.
3. **Do you understand your results, including where they fail?** A team that names its own limits
   looks like it understands. A team that oversells looks like it copied.

Everything below serves these three. Anything that serves none of them is cut.

## 2. The one story we tell

> Classic spam filters look excellent: about 98% accurate. But a spammer can fool them with small
> edits a person barely notices: spam caught drops from about 9 in 10 to under 1 in 10. Two cheap
> defenses win most of it back, to about 8 in 10. But they only protect against tricks they have
> seen, so "evasion-proof" is the question, not the answer.

Every slide is one step of this story. If someone forgets everything else, they should remember
these four numbers: **98% accurate, 9 in 10 caught, under 1 in 10 after attack, about 8 in 10 defended.**

**Why this structure:** the professor gave a ~3-hour Naive Bayes exercise. Leading with the baseline
proves we did it; the attack → defense → limit arc shows why we went further; the live demo proves
it is real code, not slides.

## 3. Priorities

### MUST explain (this is the grade)

| Topic | Why it is a must | Takeaway for the professor |
| --- | --- | --- |
| The question (one message before and after the attack) | Hooks the story in 20 seconds | Small, readable edits fool the model |
| Project 21 baseline: data, NB, the 86.6% trap | Proves we did the assignment and understand accuracy | They know why accuracy misleads on imbalanced data |
| The three attacks, one sentence and one example each | Each owner shows understanding | Each attack has a clear mechanism |
| The damage: recall about 0.9 → under 0.1 | The central result | The attack is devastating, for all 3 models |
| The two defenses, one sentence each | The answer to the problem | They understand why each works |
| The recovery: about 0.8 | The second central result | The defenses work |
| The limit: no transfer to unseen attacks | Credibility | They know where it fails |
| Live demo | Proof it is real | Everything is running code |

### Mention briefly (one sentence each, no more)

- **5 random splits, confidence intervals, McNemar test:** "We repeated everything on 5 random
  splits and tested significance, so it is not luck." Do not explain the formulas unless asked.
- **NB's clean cost:** −1.5 accuracy points with the defenses (inside our 2-point budget).
- **A3 is black-box:** it only sees the score, about 188 queries per message.
- **We compared three models** (NB, LR, SVM), and NB stays the main one, as the brief asks.

### Only if the professor asks (know it, don't present it)

- Hyperparameters and how we chose them (cross-validation on training data only; LR `C=10`,
  `class_weight=balanced`; NB `alpha=0.1` from the brief).
- Why punctuation is replaced by a space, not deleted (deleting costs LR 3 recall points).
- The brief's loading code reads 5,572 rows, not 5,574 (quote characters); we fixed it.
- Holm correction, the CI formula (t = 2.776 for 5 seeds).
- Duplicate check (403 duplicates; conclusions hold without them).
- Per-trick A1 results, ROC-AUC 0.305 under attack, top features.
- How the score is built (start + one push per known word) and the threshold at 0.

### Leave out entirely

- Code structure, file names, the test suite, git workflow.
- How the notebook, paper numbers or Streamlit deployment are built.
- The UI design process.
- Math of TF-IDF, the SVM optimisation, logistic loss.
- Any number with three decimals spoken aloud. Say "about 9 in 10", show 0.929 on the slide.

## 4. Running order and time (updated 7 Dec: the team's flow, about 10 minutes, then questions)

One file: `presentation/Evasion-Proof-Spam-Detection.pptx` (18 talk slides + 4 backup). Omar's and Yahya's
own decks were merged into it in the same design; their originals are in `presentation/team-originals/`.
Open the deck and the app before the talk.

| Part | Slides | Speaker | Time | What the professor should take away |
| --- | --- | --- | --- | --- |
| 1 | 1–4: title, the problem, one message rewritten, the three attacks | Mohammed Saeed | 2:35 | Filters count words, so readable edits fool them |
| 2 | 5–6: two defenses, live demo | Kareem Atif | 2:00 | Undo the disguise; train on attacks; it works live |
| 3a | 7–9: divider, Naive Bayes ×2 | Omar Hamdy | 1:25 | How NB decides, and why good words hit it hardest |
| 3b | 10–11: Logistic Regression ×2 | Yahya Kahilo | 1:00 | How LR weighs words; why balanced and C=10 |
| 3c | 12–13: Linear SVM ×2 | Abdullah Zain | 1:05 | Max margin; accurate but no shield |
| 4 | 14–18: measuring, damage, recovery, limits, takeaways | Mohammed Saeed | 2:25 | 9 in 10 → under 1 in 10 → about 8 in 10, and the limits |
| | **Total** | | **≈ 10:20** | about 4–5 minutes left for questions |

**Why this order works:** hook (the problem and the attacks) → fix (defenses, shown live) → under the hood
(each owner explains their filter) → proof (the numbers). Mohammed names the three filters on slide 2, so the
attacks and the demo make sense before the model parts.

**Rules for the model parts:** two slides and about one minute each, the same pattern for all three:
how the filter decides, then its key point (Naive Bayes: why good words beat it; Logistic Regression: how its
settings were chosen; SVM: why the margin is no shield). Omar's original Q&A slide is good revision material.

### If time is short

Cut in this order: the smoothing card (Omar skips it); the SVM's first slide (keep the numbers slide); the recovery chart
(say "back to about 8 in 10" on the limits slide). Never cut: the attacks, the demo, the damage table, the limits.

## 5. What to say per section, and what not to get lost in

**1–2. Opening (Mohammed).** Read the attacked message aloud and point at the three tricks.
Say: "The model said spam with +7, now ham with −53. A person reads the same ad." *Don't* explain
what a log-odds score is: "positive means spam" is enough.

**3. Baseline (Omar).** We followed the brief exactly: 5,574 SMS, 13% spam, lower-case, strip
punctuation, CountVectorizer, stratified 80/20, Multinomial NB with alpha 0.1. NB is 98.6%
accurate, *but* always saying "ham" is already 86.6%, so we judge by spam recall. *Don't* walk
through every metric table.

**4. Attacks (Abdullah, Omar, Yahya, 25 s each).**
- A1 disguise: letters swapped for look-alikes, digits or dots, so the model sees unknown words
  and ignores them.
- A2 good words: append ten normal chat words; each is evidence for ham, so they outvote the spam
  words. Hits NB hardest because NB adds evidence word by word.
- A3 synonyms: swap up to two words, picking whichever lowers the score; it only sees the score.
*Don't* describe the code or WordNet internals.

**5. Damage (Yahya).** All three attacks together: spam caught falls from about 9 in 10 to under 1
in 10, for all three models, averaged over 5 splits. Good words alone are the strongest single
attack. *Don't* read the whole table: point at the last column.

**6. Defenses (Kareem).** D1 normalize: undo the disguise before the model reads, but only into
words it saw in training, so normal SMS slang stays. D2 retrain: add attacked copies of the
*training* spam, never the test messages. *Don't* list every homoglyph.

**7. Recovery (Mohammed).** With both: back to about 8 in 10. Repeated on 5 splits and tested with
McNemar, significant every time. Linear models lose nothing on clean data.

**8. Limits (Kareem).** Trained without the good-words attack, retraining doesn't help against it
(LR 61% → 45%). NB loses 1.5 accuracy points on normal traffic. Say it plainly; this slide earns
trust.

**9. Demo (Abdullah).** Prize jackpot, Naive Bayes, defense Both. Click "All three": frame 2 HAM ·
fooled, frame 3 SPAM · caught again. Point at the blue bars: the chat words pulled it over. App
already open and loaded before the talk; if it fails, play the video and move on.

**10. Close (Mohammed).** The three takeaways, then: "Questions? Each of us can answer for our
part."

## 6. Rules for the discussion

- **Route questions to the owner.** Mohammed listens and hands over: models and attacks to their
  owner, defenses to Kareem, statistics and design to Mohammed himself.
- **Answer in two sentences, then stop.** Give the detail only if he asks again.
- **"I don't know" is allowed once, done right:** "I'm not sure; what we measured is …" Never
  guess a number.
- **Never claim what we didn't do:** no deep learning, no real deployment, no adaptive attacker, no
  hand-crafted features in the main results, no human ratings unless they are finished.
- **Don't say "evasion-proof" as a claim.** Our own result says it isn't.

## 7. Likely questions, with the owner who answers

Short answers are in `teamManual.md` Section 5; the owner must know them without notes.

| Question | Answers |
| --- | --- |
| Why is 98.6% accuracy not impressive? | Omar |
| Why stratify? Why fit the vectorizer on training data only? | Omar |
| How does Naive Bayes decide? What does alpha do? | Omar |
| Why does the good-words attack hit NB hardest? | Omar |
| Why `class_weight=balanced` and C=10 for LR? How chosen without the test set? | Yahya |
| How does A3 work without seeing the model? | Yahya |
| Does the SVM's margin make it robust? Which disguise trick hurts most? | Abdullah |
| Is the demo using real models? | Abdullah (yes: trained live, every score computed) |
| Couldn't the normalizer break normal messages? | Kareem |
| Is there leakage in adversarial training? | Kareem |
| Why does NB lose accuracy with the defenses? | Kareem |
| Why 5 seeds? Why McNemar and not a t-test? | Mohammed |
| Are the attacks realistic? Did you tune them to look dramatic? | Mohammed |
| What is the weakest part of your work? | Mohammed (attacks we designed; no adaptive attacker; no transfer) |
| Would deep learning or an LLM fix this? | Mohammed (partly for disguise; synonym and good-word attacks fool transformers too) |
| How do you know the attacked messages keep their meaning? | Mohammed (human rating sheet; give the numbers only if it is finished) |
| Who did what? | Everyone, one sentence each |

## 8. Next step

With this structure agreed, step 2 is the script: what each person says, word for word, about
20–60 seconds each, written into the slide notes. Then one timed rehearsal.
