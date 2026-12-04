"""Build (and optionally execute) the course notebook from code, so it never drifts from the repo.

    python scripts/build_notebook.py            # write the notebook
    python scripts/build_notebook.py --execute  # write it and run it top to bottom (~6 minutes)

-> notebooks/Project_21_SpamEvasion.ipynb   (rename to Project_21_<Surname>.ipynb, decision Q5)
"""
import subprocess
import sys
from pathlib import Path

import nbformat as nbf

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "notebooks" / "Project_21_SpamEvasion.ipynb"

cells = []
md = lambda s: cells.append(nbf.v4.new_markdown_cell(s.strip()))
code = lambda s: cells.append(nbf.v4.new_code_cell(s.strip()))

md("""
# Project 21: SMS Spam Detection, extended: Evasion-Proof Spam Detection

**Part 1** follows the Project 21 template step by step (Multinomial Naive Bayes, Section 6 steps 3 to 13).
**Part 2** is our extension: three evasion attacks against NB, Logistic Regression and Linear SVM,
two defenses, 5 seeds with confidence intervals, McNemar tests, and robustness checks.

Every number in the paper is produced by this notebook and saved in `results/`.
Run it top to bottom (Kernel → Restart & Run All). Part 2 takes about 6 minutes.
""")
code("""
import sys, csv, time
from pathlib import Path
ROOT = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()
sys.path.insert(0, str(ROOT))

# Step 3: imports (template Section 2.2)
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer, CountVectorizer
from sklearn.metrics import (confusion_matrix, classification_report,
                             accuracy_score, f1_score, cohen_kappa_score, roc_auc_score)
from sklearn.naive_bayes import MultinomialNB
from IPython.display import Image, display
RESULTS = ROOT / "results"
""")
md("""
## Part 1: Project 21 template

### Step 4: load the dataset
The template's line `pd.read_csv(..., sep='\\t')` reads **5,572** rows instead of 5,574: a few messages
contain quote characters, so pandas merges lines. Adding `quoting=csv.QUOTE_NONE` fixes it.
""")
code("""
df_template = pd.read_csv(ROOT / 'data/SMSSpamCollection', sep='\\t', header=None, names=['label', 'text'])
print('template code :', df_template.shape)
df = pd.read_csv(ROOT / 'data/SMSSpamCollection', sep='\\t', header=None, names=['label', 'text'],
                 quoting=csv.QUOTE_NONE)
print('with QUOTE_NONE:', df.shape)
print(df['label'].value_counts())
print('Avg message length (chars):', round(df['text'].str.len().mean(), 2))
""")
md("### Step 5: exploratory data analysis")
code("""
print(df.shape)
print(df['label'].value_counts(normalize=True).round(3))
print('Avg text length (words):', round(df['text'].str.split().str.len().mean(), 2))
print('Duplicate messages:', df['text'].duplicated().sum())
df[['text', 'label']].sample(5, random_state=42)
""")
md("### Step 6: train/test split (80/20, stratified, random_state=42)")
code("""
df['label'] = (df['label'] == 'spam').astype(int)
y = df['label']; X = df['text']
class_names = ['Ham', 'Spam']; class_indices = [0, 1]
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)
print('Train', len(X_train), '/ Test', len(X_test))

from src.data import load_sms          # our project loader must give the identical split
Xtr2, Xte2, _, _ = load_sms(42)
assert list(X_train) == Xtr2 and list(X_test) == Xte2
""")
md("""
### Figure 2: class distribution (training set)
""")
code("""
ax = y_train.map({0: 'Ham', 1: 'Spam'}).value_counts().plot.bar(color='#257de0', rot=0)
ax.set_ylabel('messages'); ax.set_title('Training set class distribution'); plt.show()
""")
md("""
### Step 7: vectorise
Template preprocessing: lowercase, **strip punctuation**, CountVectorizer(stop_words='english', min_df=2).
We strip punctuation by replacing it with a space (decision Q1 in `notes.md`: deleting it would glue
URLs and prices into unique tokens and cost recall). `_Preprocessor` does exactly that.
""")
code("""
from src.models import _Preprocessor
vec = CountVectorizer(preprocessor=_Preprocessor(), stop_words='english', min_df=2, max_df=0.95)
X_train_vec = vec.fit_transform(X_train)
X_test_vec = vec.transform(X_test)
feature_names = vec.get_feature_names_out().tolist()
print('Vocabulary size:', len(feature_names))
""")
md("### Steps 8 and 9: train the model and predict")
code("""
clf = MultinomialNB(alpha=0.1, fit_prior=True)
t0 = time.perf_counter(); clf.fit(X_train_vec, y_train); train_s = time.perf_counter() - t0
t0 = time.perf_counter(); y_pred = clf.predict(X_test_vec); infer_ms = 1000 * (time.perf_counter() - t0) / len(y_test)
y_proba = clf.predict_proba(X_test_vec)
print(f'train {train_s:.4f} s, inference {infer_ms:.4f} ms per message')
""")
md("### Step 10: confusion matrix (Figure 1)")
code("""
cm = confusion_matrix(y_test, y_pred, labels=class_indices)
sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', xticklabels=class_names, yticklabels=class_names)
plt.xlabel('Predicted'); plt.ylabel('True'); plt.show()
""")
md("### Step 11: classification report")
code("print(classification_report(y_test, y_pred, target_names=class_names, digits=4))")
md("### Step 12: overall metrics")
code("""
print('Accuracy   :', round(accuracy_score(y_test, y_pred), 4))
print('Macro F1   :', round(f1_score(y_test, y_pred, average='macro'), 4))
print('Weighted F1:', round(f1_score(y_test, y_pred, average='weighted'), 4))
print('Kappa      :', round(cohen_kappa_score(y_test, y_pred), 4))
print('ROC-AUC    :', round(roc_auc_score(y_test, y_proba[:, 1]), 4))
""")
md("### Step 13: class-conditional statistics and top features")
code("""
print('Class priors:', np.exp(clf.class_log_prior_).round(4))
print('Feature log-probs shape:', clf.feature_log_prob_.shape)
ratio = clf.feature_log_prob_[1] - clf.feature_log_prob_[0]
print('Top-5 spam features:', [feature_names[i] for i in np.argsort(-ratio)[:5]])
print('Top-5 ham features :', [feature_names[i] for i in np.argsort(ratio)[:5]])
""")
md("""
### Section 7 tables for all three models (and the majority baseline)
`scripts/compendium.py` produces every template table for NB, LR and SVM, plus the EDA and top-feature
tables. The NB numbers must match the cells above.
""")
code("""
%run {ROOT}/scripts/compendium.py
assert abs(pd.read_csv(RESULTS / 'compendium_overall.csv').set_index('model').loc['nb', 'accuracy']
           - accuracy_score(y_test, y_pred)) < 1e-12
""".replace("{ROOT}", "$ROOT"))
md("""
## Part 2: Extension: attacks and defenses

Threat model and attack contract: `attackSpec.md`. Every attack changes **test spam only**, works on raw
text, and is deterministic. Defenses: D1 normalization, D2 adversarial training (training spam only).

### Day 2 checkpoint: do the attacks hurt, and are they readable?
""")
code("%run $ROOT/scripts/attack_checkpoint.py")
md("### Damage vs attack strength (base models)")
code("""
%run $ROOT/scripts/damage_vs_strength.py
display(Image(str(RESULTS / 'damage_vs_strength.png')))
""")
md("### The full grid: 3 models × 4 defense configs × 5 conditions, 5 seeds (300 cells)")
code("""
from src.run_grid import run
from src.config import SEEDS
for s in SEEDS:
    run(s)
""")
md("### Statistics: 95% confidence intervals, clean cost, McNemar (Holm-corrected)")
code("%run $ROOT/scripts/stats_ci.py")
md("### Robustness: leave-one-attack-out, A1 per trick, duplicates removed")
code("""
%run $ROOT/scripts/extra_experiments.py
run(42, dedup=True)
""")
md("### Figures")
code("""
%run $ROOT/scripts/figures.py
for f in ['before_after.png', 'roc_pr.png', 'cm_nb.png', 'cm_lr.png', 'cm_svm.png']:
    display(Image(str(RESULTS / f)))
""")
md("### Human meaning check (filled in by the team, see `human_eval/sheet.csv`)")
code("%run $ROOT/scripts/human_eval.py summary")
md("""
### Paper numbers
Regenerates the tables and macros that the LaTeX paper includes, so the paper never contains a
hand-typed number.
""")
code("%run $ROOT/scripts/paper_numbers.py")

nb = nbf.v4.new_notebook(cells=cells, metadata={"kernelspec": {"name": "python3", "display_name": "Python 3",
                                                               "language": "python"}})
OUT.parent.mkdir(exist_ok=True)
nbf.write(nb, OUT)
print(f"wrote {OUT}")
if "--execute" in sys.argv:
    subprocess.run([sys.executable, "-m", "jupyter", "nbconvert", "--to", "notebook", "--execute",
                    "--inplace", "--ExecutePreprocessor.timeout=1800", str(OUT)], check=True)
    print("executed OK")
