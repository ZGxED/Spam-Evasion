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
pytest -q                       # 9 tests, must pass
python scripts/baseline.py      # 4459 / 1115 split + 3 baselines -> results/baseline_seed42.csv
python -m src.run_grid --seed 42   # fills whatever cells are implemented so far
```

## Who owns what
| File | Owner | Status |
| --- | --- | --- |
| `src/data.py`, `src/models.py` | P1 | done |
| `src/metrics.py` | P5 | done (tested) |
| `src/run_grid.py` | P5 | skeleton runs; fills as attacks/defenses land |
| `src/attacks.py`: `obfuscate`, `add_good_words` | P2 | stub (Day 2) |
| `src/attacks.py`: `synonym_swap` | P3 | stub (Day 2) |
| `src/defenses.py`: `make_normalizer` | P3 | stub (Day 4) |
| `src/defenses.py`: `augment_train` | P4 | draft from the plan, refine Day 3 |

## Rules
- One branch per person (`p1-data`, `p2-attacks`, ...). PR into `main`, reviewed by someone else.
  Never commit to `main` directly after Day 1.
- Attacks/defenses work on **raw text before the vectorizer**. Attacked data comes from
  **training** spam only. Never hand-type a number into the paper; it comes from `results/`.
- `src/config.py` strengths are frozen on Day 3.
- `make_normalizer` must return a picklable object (class with `__call__`), or joblib/demo breaks.
