# Evasion-Proof Spam Detection

Adversarial attacks and defenses on classical ML spam classifiers (NB, LR, Linear SVM) on the
SMS Spam Collection. Extends Project 21 of the AI compendium. Full plan: `DETAILED_PLAN.md`.

## Setup
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -c "import nltk; nltk.download('wordnet')"
```
Dataset: `data/SMSSpamCollection` (tab-separated `label<TAB>text`, 5,574 rows). Do not edit it.

## Day 1 gate
```bash
pytest -q                       # 19 tests, must pass
python scripts/baseline.py      # 4459 / 1115 split + 3 baselines -> results/baseline_seed42.csv
python scripts/compendium.py    # professor's Section 7 tables -> results/compendium_*.csv
python scripts/attack_checkpoint.py    # attack gate + readable samples
python scripts/damage_vs_strength.py   # results/damage_vs_strength.png
python -m src.run_grid --seed 42   # fills whatever cells are implemented so far
```

## Who owns what
Roles follow the team split (4 Dec): P1 Naive Bayes, P2 Logistic Regression, P3 Linear SVM,
P4 Defenses, P5 Lead (architecture, attack design, final evaluation, presenter). Full plan:
`implementationPlan.md`; status: `progress.md`; facts and decisions: `notes.md`; study: `studyGuide.md`.
The role table in `DETAILED_PLAN.md` is outdated.

| File | Owner | Status |
| --- | --- | --- |
| `src/data.py` | P1 | done |
| `src/models.py`, `src/config.py` | P5 (one model each: P1 NB, P2 LR, P3 SVM) | done; Q1/Q2 applied |
| `src/metrics.py`, `scripts/compendium.py` | P5 | done (tested) |
| `src/run_grid.py` | P5 | skeleton runs; fills as attacks/defenses land |
| `src/attacks.py`: `add_good_words` (A2) | P1 | done; owner review pending |
| `src/attacks.py`: `synonym_swap` (A3) | P2 | done; owner review pending |
| `src/attacks.py`: `obfuscate` (A1) | P3 | done; owner review pending |
| `src/defenses.py`: `make_normalizer` (D1) | P4 | stub (Day 4) |
| `src/defenses.py`: `augment_train` (D2) | P4 | runs with A1+A2+A3; leave-one-out pending |

## Rules
- One branch per person (`p1-data`, `p2-attacks`, ...). PR into `main`, reviewed by someone else.
  Never commit to `main` directly after Day 1.
- Attacks/defenses work on **raw text before the vectorizer**. Attacked data comes from
  **training** spam only. Never hand-type a number into the paper; it comes from `results/`.
- `src/config.py` strengths are frozen on Day 3.
- `make_normalizer` must return a picklable object (class with `__call__`), or joblib/demo breaks.
