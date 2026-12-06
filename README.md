# Evasion-Proof Spam Detection

**Team:** Abdullah Zain, Mohammed Saeed, Yahya Kahilo, Omar Hamdy, Kareem Atif · AASTMT ·
supervised by Prof. Mohamed Elhamahmy.

Adversarial attacks and defenses on classical ML spam classifiers (Naive Bayes, Logistic Regression,
Linear SVM) on the SMS Spam Collection. Extends Project 21 (SMS Spam Detection) of the AI compendium.

**Result in one line:** the three models catch about 9 in 10 spam messages on clean data, under 1 in 10
after a readable combined attack, and about 8 in 10 again with normalization plus adversarial
training. But adversarial training does not transfer to attacks it has not seen.

**Who is who:** P1 Omar Hamdy (Naive Bayes, A2) · P2 Yahya Kahilo (Logistic Regression, A3) · P3 Abdullah Zain (Linear SVM, A1, UI) · P4 Kareem Atif (defenses) · P5 Mohammed Saeed (lead, evaluation, presenter).

| Start here | |
| --- | --- |
| What is left, status, headline numbers | [progress.md](progress.md) |
| Plan, owners, schedule | [implementationPlan.md](implementationPlan.md) |
| Facts, decisions (Q1–Q9), findings | [notes.md](notes.md) |
| Threat model and attack contract | [attackSpec.md](attackSpec.md) |
| **Run, study, test, professor Q&A (start here)** | [teamManual.md](teamManual.md) |
| **Presentation strategy (who says what, in what order, why)** | [presentationStrategy.md](presentationStrategy.md) |
| What to study / test yourself | [studyGuide.md](studyGuide.md), [selfTest.md](selfTest.md) |
| Professor's brief | [Prof. Look at the project.md](Prof.%20Look%20at%20the%20project.md) |
| Paper (LaTeX) | [paper/](paper/README.md) |

## Setup
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -c "import nltk; nltk.download('wordnet')"
pytest -q                                   # 23 tests, must pass
```
Dataset: `data/SMSSpamCollection` (tab-separated `label<TAB>text`, 5,574 rows). Do not edit it.

## Reproduce everything

One command (about 6 minutes) rebuilds and runs the course notebook, which runs every step below:
```bash
python scripts/build_notebook.py --execute  # -> notebooks/Project_21_SpamEvasion.ipynb
```
Or step by step (every output goes to `results/`):
```bash
python scripts/compendium.py                # Project 21 template tables, EDA, top features
python scripts/attack_checkpoint.py         # attacks: damage gate, readable samples, A3 cost
python scripts/damage_vs_strength.py        # damage vs attack strength
python -m src.run_grid --all                # 3 models x 4 defenses x 5 conditions x 5 seeds
python -m src.run_grid --seed 42 --dedup    # duplicate-leakage check
python scripts/stats_ci.py                  # 95% CIs, clean cost, McNemar + Holm
python scripts/extra_experiments.py         # leave-one-attack-out, A1 per trick
python scripts/figures.py                   # paper figures
python scripts/human_eval.py summary        # after the team rated human_eval/sheet.csv
python scripts/paper_numbers.py             # numbers and tables for paper/main.tex
```

## The UI
```bash
streamlit run demo/app.py
```
Type or pick a spam message, apply any attack, switch defenses on, and browse every result table and
figure. Models train on first use (a few seconds) and are cached.

## Layout
| Path | What | Owner |
| --- | --- | --- |
| `src/data.py` | loading, split, token lists, duplicate removal | P1 |
| `src/models.py`, `src/config.py` | pipelines (strip punctuation → vectorizer → model), frozen settings | P5 (P1 NB, P2 LR, P3 SVM) |
| `src/attacks.py` | A1 `obfuscate` (P3), A2 `add_good_words` (P1), A3 `synonym_swap` (P2) | spec: P5 |
| `src/defenses.py` | D1 `Normalizer`, D2 `augment_train` | P4 |
| `src/metrics.py` | template metrics, ASR, clean cost, McNemar, CI | P5 |
| `src/run_grid.py` | the experiment grid, per-cell predictions | P5 |
| `scripts/` | every experiment, figure and paper-number script | see each docstring |
| `demo/app.py` | Streamlit UI | P3 |
| `human_eval/` | meaning-preservation sheet (rated by people) | P1–P4 |
| `paper/` | IEEE manuscript, generated numbers and figures | P5 |
| `results/` | every CSV and figure (generated, committed) | — |

## Rules
- One branch per person. PR into `main`, reviewed by someone else. No direct commits to `main`.
- Attacks and defenses work on **raw text before the vectorizer**. Attacked training data comes
  from **training** spam only.
- Never hand-type a number into the paper: it comes from `results/` via `scripts/paper_numbers.py`.
- `src/config.py` strengths and hyperparameters are frozen.
- Human ratings come from people, never from a script or an AI.
