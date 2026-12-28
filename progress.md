# Progress

Status board. Update your own rows in every PR. Plan and owners: [implementationPlan.md](implementationPlan.md).

Legend: ✅ done · 🟡 in progress · ⬜ not started · ⛔ blocked

**Today:** Day 1 (Fri 4 Dec 2026). **Internal deadline:** Thu 10 Dec. **Official deadline:** Mon 14 Dec.
**Next gate:** Sat 5 Dec: a submittable compendium version (NB, every `[INSERT]` filled), and every owner can explain their attack (`selfTest.md`).

---

## Done so far

| Date | What | Evidence |
| --- | --- | --- |
| 1 Dec | Day 1 skeleton: data loading, 3 models, metrics, grid runner, 9 tests | commit `2a08fab` |
| 1 Dec | Compendium split reproduced: 4,459 train / 1,115 test | `tests/test_core.py`, `scripts/baseline.py` |
| 1 Dec | Clean baselines, seed 42 | `results/baseline_seed42.csv` |
| 4 Dec | Professor's Project 21 brief added to the repo | `Prof. Look at the project.md` |
| 4 Dec | Fit analysis against the brief; team split reviewed; plan, notes and study guide written | this file, `implementationPlan.md`, `notes.md`, `studyGuide.md` |

Clean baseline, seed 42 (Q1 and Q2 applied; full tables in `results/compendium_*.csv`):

| Model | Accuracy | Spam precision | Spam recall | Spam F1 |
| --- | --- | --- | --- | --- |
| NB | 0.9857 | 0.9586 | 0.9329 | 0.9456 |
| LR | 0.9785 | 0.9139 | 0.9262 | 0.9200 |
| SVM | 0.9848 | 0.9853 | 0.8993 | 0.9404 |
| Majority baseline | 0.8664 | — | 0 | 0 |

Grid seed 42: 30 of 60 cells (base and D2; D1 configs wait for the normalizer). Spam recall:

| Model | Config | Clean | A1 | A2 | A3 | Combined |
| --- | --- | --- | --- | --- | --- | --- |
| NB | base | 0.933 | 0.913 | 0.443 | 0.812 | 0.107 |
| NB | D2 | 0.953 | 0.953 | 0.926 | 0.832 | 0.799 |
| LR | base | 0.926 | 0.872 | 0.611 | 0.826 | 0.060 |
| LR | D2 | 0.926 | 0.919 | 0.919 | 0.859 | 0.779 |
| SVM | base | 0.899 | 0.839 | 0.523 | 0.732 | 0.040 |
| SVM | D2 | 0.919 | 0.913 | 0.913 | 0.826 | 0.779 |

---

## Status per person

### P1: Multinomial NB (+ A2, EDA, compendium baseline)
| Task | Status |
| --- | --- |
| EDA cells and class-distribution chart | ⬜ |
| Compendium Section 7 for NB | 🟡 tables generated; figures + write-up pending |
| Majority-class baseline | ✅ numbers in `compendium_overall.csv`; interpret in Discussion (c) |
| Top-5 features, priors | ⬜ |
| CV table (alpha) | 🟡 CV run, write-up pending |
| A2 `add_good_words` | ✅ code · ⬜ P1 review and own it |
| Duplicate sensitivity run | ⬜ |
| Paper sections | ⬜ |

### P2: Logistic Regression (+ A3, curves)
| Task | Status |
| --- | --- |
| Compendium Section 7 for LR | 🟡 tables generated; figures + write-up pending |
| Top-5 features from `coef_` | ⬜ |
| CV table (C, class_weight) | 🟡 CV run, write-up pending |
| A3 `synonym_swap` | ✅ code · ⬜ P2 review and own it |
| ROC / PR curves (all models) | ⬜ |
| Paper sections | ⬜ |

### P3: Linear SVM (+ A1, final UI)
| Task | Status |
| --- | --- |
| Compendium Section 7 for SVM | 🟡 tables generated; figures + write-up pending |
| Top-5 features from `coef_` | ⬜ |
| CV table (C, class_weight) | 🟡 CV run, write-up pending |
| A1 `obfuscate` | ✅ code · ⬜ P3 review and own it · ⬜ per-trick effect |
| Final UI (Day 6) | ⬜ |
| UI recording | ⬜ |
| Paper sections | ⬜ |

### P4: Defenses
| Task | Status |
| --- | --- |
| D1 `make_normalizer` | ⬜ |
| Fix the vocabulary passed to D1 in `run_grid.py` | ⬜ |
| D2 with A1 + A2 + A3 | ✅ runs in the grid · ⬜ P4 review, explain NB clean cost |
| Leave-one-attack-out | ⬜ |
| Clean-cost check | ⬜ |
| Paper sections | ⬜ |

### P5: Lead, architecture, attack design, final evaluation
| Task | Status |
| --- | --- |
| Extend `metrics.py` (macro/weighted F1, Kappa, AUC, timing) + `compendium_report` | ✅ |
| `scripts/compendium.py` (Section 7 tables, all models + majority baseline) | ✅ |
| Q1/Q2 evidence (`scripts/decisions_q1_q2.py`) | ✅ |
| Strip-by-space + Q2 hyperparameters in the base pipeline | ✅ |
| Pin `requirements.txt` | ✅ |
| Attack specification / threat model (`attackSpec.md`) | ✅ |
| Freeze `config.py` (Day 3) | ✅ |
| Grid runner | 🟡 30/60 cells (D1 missing) |
| 5 seeds + CI + McNemar | ⬜ |
| Plots | 🟡 damage vs strength ✅ |
| Notebook | ⬜ |
| Paper merge + presentation | ⬜ |

---

## Evidence checklist

| # | Evidence | File | Status |
| --- | --- | --- | --- |
| 1 | Notebook, top to bottom | `notebooks/Project_21_<Surname>.ipynb` | ⬜ |
| 2 | Compendium split and baselines | `results/baseline_seed42.csv` | ✅ |
| 2b | Hyperparameter CV and punctuation evidence | `results/decision_q2_cv.csv`, `results/decision_q1_strip_punct.csv` | ✅ |
| 3 | Compendium Section 7 tables, 3 models | `results/compendium_*.csv` | 🟡 tables ✅, figures ⬜ |
| 4 | Damage table | `results/grid_seed42.csv` | 🟡 30/60 (base + D2) |
| 5 | 5-seed table with 95% CI | `results/summary_ci.csv` | ⬜ |
| 6 | McNemar p-values | `results/mcnemar.csv` | ⬜ |
| 7 | Damage vs strength plot | `results/damage_vs_strength.png` | ✅ |
| 8 | Confusion matrices | `results/cm_*.png` | ⬜ |
| 9 | Human evaluation | `human_eval/sheet.csv` | ⬜ |
| 10 | Duplicate check | `results/dedup_seed42.csv` | ⬜ |
| 11 | Final UI and recording (Day 6) | `demo/app.py`, `demo/demo.mp4` | ⬜ |
| 12 | Paper | `paper/` | ⬜ |
| 13 | Attack checkpoint and readability samples | `results/attack_checkpoint_seed42.csv`, `results/attack_samples_seed42.csv` | ✅ |

---

## Daily log

Add one line per standup: what was finished, what is next, any blocker.

- **4 Dec:** Professor's brief reviewed. Plan files added. Split decided (rebalanced: one attack per model owner). Deadline set: internal 10 Dec, official 14 Dec. Still open: Q1, Q2, Q3, Q5 (`notes.md`; decisions renamed from D1 to D6 to avoid clashing with defenses D1/D2).
- **4 Dec (later):** Q1/Q2 evidence produced. Strip by space = identical results; strip by delete costs LR 3 recall points. LR with default settings misses 27% of spam in CV; C=10 balanced fixes it. Needs team OK.
- **4 Dec (evening):** Q1/Q2 decided and applied (`p5-base-pipeline`). Metrics for the template added, `scripts/compendium.py` writes all Section 7 tables. Requirements pinned. 14 tests pass. LR recall 0.839 -> 0.926.
- **4 Dec (night):** Days 2–3 code done early on `attacks-day2-3`: A1/A2/A3, attack spec, checkpoint (gate PASS), strengths frozen, damage-vs-strength figure, D2 with A3, 30/60 grid cells. UI moved to Day 6. Owners must now review and own their attack.
