# Paper

IEEE conference manuscript (`IEEEtran`), covering the nine sections the Project 21 template asks
for (Description, Problem Statement, Challenges, Dataset, Preprocessing, Implementation, Results,
Discussion, Conclusion).

## Compile (Overleaf, 2 minutes)

1. `python scripts/paper_numbers.py` (regenerates `generated/` and `figures/` from `results/`)
2. Zip the whole `paper/` folder and upload it to Overleaf: *New Project → Upload Project*.
3. Compiler: pdfLaTeX. Main document: `main.tex`.

## Rules

- **Never type a number into `main.tex`.** Every number is a macro from `generated/numbers.tex`
  (written by `scripts/paper_numbers.py`). Need a new number? Add a `mac(...)` line there.
- `generated/` and `figures/` are generated: do not edit them by hand.
- Red `[...]` markers (`\todo{}`) are things only the team can fill in: author names, department,
  emails. The human-evaluation numbers show **[pending]** until every row of
  `human_eval/sheet.csv` is rated; then run `python scripts/human_eval.py summary` and
  `python scripts/paper_numbers.py` again.

## Who checks which section

| Section | Writer / reviewer |
| --- | --- |
| Abstract, Introduction, Conclusion | P5 |
| Background and Challenges, Dataset and Preprocessing | P1 |
| Methods: models | P1 (NB), P2 (LR), P3 (SVM) |
| Methods: attacks | P3 (A1), P1 (A2), P2 (A3) |
| Methods: defenses, robustness checks | P4 |
| Results, statistics | P5 |
| Discussion | everyone, merged by P5 |
