# Progress

Status board. Plan and owners: [implementationPlan.md](implementationPlan.md). Self-test: [selfTest.md](selfTest.md).

Legend: ✅ done · 🟡 in progress · ⬜ not started · ⛔ blocked

**Status, 4 Dec (night):** all code, experiments, figures, the notebook, the UI and the paper draft are done
(branch `finish-all`). **What is left can only be done by people:** owning and explaining the work,
the human ratings, names in the paper, the demo recording and the rehearsal. See "What is left" below.
**Deadline: two days. Day 1 = Sat 5 Dec, Day 2 = Sun 6 Dec (submit).** Plan: `teamManual.md` Section 2.

---

**Who is who:** P1 Omar Hamdy (Naive Bayes, A2) · P2 Yahya Kahilo (Logistic Regression, A3) · P3 Abdullah Zain (Linear SVM, A1, UI) · P4 Kareem Atif (defenses) · P5 Mohammed Saeed (lead, evaluation, presenter).

## What is left (people only)

| # | Task | Who | By | Status |
| --- | --- | --- | --- | --- |
| 1 | **Own your part:** read your code and paper section, pass Level 3 of `selfTest.md` | everyone | Day 1 | ⬜ |
| 2 | **Human ratings:** fill `score` in `human_eval/sheet.csv` (your rows only), then `python scripts/human_eval.py summary` | P1 (A3 rows), P2 (A1), P3 (A2), P4 (combined) | Day 1 | ⬜ |
| 3 | Names in `paper/main.tex` and on the slide cover | P5 | Day 1 | ✅ (6 Dec; department line says AASTMT only, emails omitted) |
| 4 | Rename the notebook to `Project_21_<Surname>.ipynb` (decision Q5) | P5 | Day 1 | ⬜ |
| 5 | Compile the paper on Overleaf (`paper/README.md`), read it, fix wording | P5 merges, everyone reviews their section | Day 2 | ⬜ |
| 6 | Re-run `python scripts/paper_numbers.py` after the ratings, re-upload to Overleaf | P5 | Day 1 evening | ⬜ |
| 7 | Record a 2–3 minute UI demo `demo/demo.mp4` (`streamlit run demo/app.py`) | P3 | Day 1 | ⬜ |
| 8 | Fresh-clone test by someone who did not write the code (optional; done once on 4 Dec) | P4 | if time | ⬜ |
| 9 | Rehearse the 5-minute talk (twice if time), everyone speaks; one-minute talk per person | everyone | Day 2 | ⬜ |

**Slides:** 10-slide deck with speaker notes (who says what, about 5 minutes): https://claude.ai/artifact/9JmgJf2yajp7p8a1QzwM82 (private to the lead until shared). Cover filled with the team and supervisor (6 Dec).

---

## Headline results (5 seeds, mean; full table `results/summary_ci.csv`)

Spam recall:

| Model | Defense | Clean | A1 | A2 | A3 | Combined | Clean accuracy |
| --- | --- | --- | --- | --- | --- | --- | --- |
| NB | none | 0.929 | 0.914 | 0.379 | 0.824 | 0.090 | 98.39% |
| NB | D1+D2 | 0.954 | 0.953 | 0.919 | 0.859 | 0.809 | 96.91% |
| LR | none | 0.926 | 0.867 | 0.568 | 0.797 | 0.042 | 98.42% |
| LR | D1+D2 | 0.936 | 0.934 | 0.930 | 0.816 | 0.838 | 98.53% |
| SVM | none | 0.894 | 0.812 | 0.517 | 0.705 | 0.030 | 98.48% |
| SVM | D1+D2 | 0.925 | 0.922 | 0.928 | 0.801 | 0.835 | 98.76% |

The project's four claims (`DETAILED_PLAN.md` Section 1):

| Claim | Result |
| --- | --- |
| 1. Accurate on clean data, large recall loss under attack | ✅ recall 0.89–0.93 clean → 0.03–0.09 under the combined attack |
| 2. A defense recovers a meaningful part | ✅ D1+D2: 0.81–0.84 under the combined attack |
| 3. Small clean cost (< 2 points) | ✅ LR and SVM: none. NB: −1.47 ± 0.41 points (inside the budget, but significant) |
| 4. Not luck | ✅ 5 seeds with CIs; McNemar significant in 5/5 seeds for all 9 model-defense pairs under the combined attack |
| Honest caveat | Adversarial training does **not** transfer to an unseen attack (leave-one-attack-out) |

---

## Evidence checklist

| # | Evidence | File | Status |
| --- | --- | --- | --- |
| 1 | Notebook, top to bottom | `notebooks/Project_21_SpamEvasion.ipynb` | ✅ (rename, task 4) |
| 2 | Compendium split and baselines | `results/baseline_seed42.csv`, `results/compendium_*.csv` | ✅ |
| 3 | EDA, top-5 features, NB priors, CV configurations | `results/eda.csv`, `top_features.csv`, `nb_attributes.csv`, `decision_q2_cv.csv` | ✅ |
| 4 | Damage table, 60 cells × 5 seeds | `results/grid_seed{42,1,2,3,4}.csv` | ✅ |
| 5 | 5-seed table with 95% CI, clean cost | `results/summary_ci.csv`, `results/clean_cost_ci.csv` | ✅ |
| 6 | McNemar (Holm-corrected) | `results/mcnemar.csv`, `results/mcnemar_summary.csv` | ✅ |
| 7 | Damage vs strength | `results/damage_vs_strength.png` | ✅ |
| 8 | Confusion matrices, ROC/PR, class distribution, before/after | `results/cm_*.png`, `roc_pr.png`, `class_distribution.png`, `before_after.png` | ✅ |
| 9 | Leave-one-attack-out, A1 per trick | `results/loao_seed42.csv`, `results/a1_tricks_seed42.csv` | ✅ |
| 10 | Duplicate check | `results/grid_seed42_dedup.csv` | ✅ |
| 11 | Attack checkpoint, samples, A3 cost | `results/attack_checkpoint_seed42.csv`, `attack_samples_seed42.csv`, `a3_queries_seed42.csv` | ✅ |
| 12 | Human evaluation | `human_eval/sheet.csv` → `human_eval/summary.csv` | 🟡 sheet ready, ratings ⬜ |
| 13 | Final UI | `demo/app.py` | ✅ |
| 14 | Demo recording | `demo/demo.mp4` | ⬜ |
| 15 | Paper | `paper/main.tex` + `paper/generated/` | 🟡 draft complete, names + ratings + Overleaf compile ⬜ |

---

## Status per person (code)

All code is written and tested (23 tests). Each owner must still **review, own and be able to explain** their part.

| Person | Part | Code | Owner review |
| --- | --- | --- | --- |
| P1 | NB, A2, EDA, compendium tables, duplicate check | ✅ | ⬜ |
| P2 | LR, A3, ROC/PR curves | ✅ | ⬜ |
| P3 | SVM, A1 (+ per-trick), final UI | ✅ | ⬜ |
| P4 | D1 normalizer, D2, leave-one-attack-out, clean cost | ✅ | ⬜ |
| P5 | pipeline, metrics, grid, statistics, figures, notebook, paper | ✅ | ⬜ |

---

## Daily log

- **4 Dec:** Professor's brief reviewed. Plan files added. Split decided (rebalanced: one attack per model owner). Deadline set: internal 10 Dec, official 14 Dec.
- **4 Dec (later):** Q1/Q2 evidence produced and applied: strip punctuation by space; LR C=10 balanced (CV recall 0.729 → 0.921).
- **4 Dec (evening):** Template metrics, `scripts/compendium.py`, pinned requirements.
- **4 Dec (night, 1):** Days 2–3: attacks A1/A2/A3, attack spec, checkpoint PASS, strengths frozen, damage-vs-strength.
- **4 Dec (night, 2):** Days 4–7 code done on `finish-all`: D1 normalizer, full grid × 5 seeds, CIs, McNemar + Holm, LOAO, per-trick, dedup, all figures, human-eval sheet, Streamlit UI (tested in a real browser), notebook (executes top to bottom), LaTeX paper with generated numbers. Remaining work is people-only (table above).
