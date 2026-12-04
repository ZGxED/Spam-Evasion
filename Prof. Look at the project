PROJECT 21 · Tier 3 Harder (NLP)
SMS Spam Detection
Classifier: Multinomial Naive Bayes · Dataset: SMS Spam Collection · Effort: ~3 hours
1. Description
This project investigates the application of Multinomial Naive Bayes to the SMS Spam
Collection from UCI ML Repository (ID 482) / Hugging Face. The dataset contains 5574 SMS
messages × 2 columns (text + label) and the target variable comprises 2 Spam (747) / Ham
(4827). MultinomialNB is the canonical classifier for bag-of-words text classification: it models
P(word | class) as a multinomial and applies Bayes' rule. It trains in milliseconds, scales to large
vocabularies, and is the standard baseline for any spam / sentiment / topic task. The project is
structured around the Tier 3 difficulty tier and requires approximately ~3 hours of student effort.
The student is expected to load the dataset from the official source, apply the preprocessing
pipeline described in Section 5, train the assigned classifier with the hyperparameters in Section
6, evaluate it with the confusion matrix and per-class metrics shown in Section 7, and discuss the
results in the context of the dataset's known challenges (Section 3). The submission format is a
filled IEEE-style manuscript plus a reproducible Python notebook.
2. Problem Statement
Given the free-form text of an SMS message, build a Multinomial Naive Bayes classifier
that predicts whether the message is spam or ham (legitimate).
3. Challenges
SMS messages are short, informal, and full of abbreviations ('u', 'ur', '2moro'). A standard
TF-IDF vectoriser misses many spam signals (e.g. ALL CAPS, exclamation runs, URLs). The
student must decide whether to add hand-crafted features or rely purely on TF-IDF.
Why this matters:
Introduces the gap between bag-of-words and real text features, and motivates the move to
embeddings and LLMs in later courses.
4. Dataset
Attribute Value
Name SMS Spam Collection
Source UCI ML Repository (ID 482) / Hugging Face
Attribute Value
URL https://archive.ics.uci.edu/ml/datasets/SMS+Spam+Collection+Dataset
Size 5574 SMS messages × 2 columns (text + label)
Features Free-form SMS text, one per row
Target classes 2 Spam (747) / Ham (4827)
Class balance Heavily imbalanced: 13.4% spam / 86.6% ham
Suggested split 80% train / 20% test, stratified
5. Required Preprocessing
Apply the following preprocessing steps before training. Fit every transformer on the
training set only; transform the test set.
• Lowercase the text.
• Strip punctuation.
• Vectorise with CountVectorizer (stop_words='english', min_df=2).
• Stratified 80/20 split.
Required libraries:
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer, CountVectorizer
from sklearn.metrics import (confusion_matrix, classification_report,
 accuracy_score, f1_score, cohen_kappa_score)
from sklearn.naive_bayes import MultinomialNB
Dataset loading code:
import pandas as pd
df = pd.read_csv('data/SMSSpamCollection', sep='\t', header=None, names=['label','text'])
print(df.shape)
print(df['label'].value_counts())
print('Avg message length:', df['text'].str.len().mean())
print(df.sample(5, random_state=42))
6. Step-by-Step Implementation and Training
Follow the steps below in order. Each step lists the action, the Python code, and the expected
output. The student should not skip the exploration step it feeds the Discussion section.
Hyperparameter configuration:
Hyperparameter Value Description
alpha 0.1 Laplace smoothing lower alpha because vocabulary is
small.
fit_prior True Learn class priors (reflects 13% spam rate).
Model instantiation:
clf = MultinomialNB(
 alpha=0.1,
 fit_prior=true
)
Step 1. Environment setup
Create a virtual environment and install the required packages.
python -m venv venv
source venv/bin/activate # (Windows: venv\Scripts\activate)
pip install pandas numpy scikit-learn matplotlib seaborn jupyter
Expected output: All packages installed without errors.
Step 2. Open a notebook
Launch Jupyter and create Project_21_<Surname>.ipynb.
jupyter notebook
Expected output: Empty notebook ready.
Step 3. Import libraries
Paste the imports from Section 2.2 into the first cell and run it.
Expected output: No errors; all imports succeed.
Step 4. Load the dataset
Run the loading code from Section 2.3.
Expected output: Shape (5574, 2); label counts ham=4827, spam=747.
Step 5. Exploratory data analysis
Print structure, class distribution, and a first look at the features.
print(df.shape)
print(df['label'].value_counts())
print('Avg text length:', df['text'].str.split().str.len().mean())
df[['text','label']].sample(5, random_state=42)
Expected output: Class counts, average word count, and 5 random samples.
Step 6. Train/test split
80% train / 20% test, stratified with random_state=42.
import pandas as pd
url = 'https://archive.ics.uci.edu/ml/machine-learningdatabases/00228/smsspamcollection.zip'
# Download and unzip; read SMSSpamCollection
df = pd.read_csv('data/SMSSpamCollection', sep='\t', header=None, names=['label','text'])
df['label'] = (df['label']=='spam').astype(int)
y = df['label']; X = df['text']
class_names = ['Ham','Spam']; class_indices = [0,1]
feature_names = ['tfidf_features']
X_train, X_test, y_train, y_test = train_test_split(
 X, y, test_size=0.2, stratify=y, random_state=42
)
Expected output: Train 4459 / Test 1115.
Step 7. Vectorise text (TF-IDF or Count)
Fit the vectoriser on the training texts only; transform both splits.
from sklearn.feature_extraction.text import CountVectorizer
vec = CountVectorizer(lowercase=True, stop_words='english', min_df=2, max_df=0.95)
X_train_vec = vec.fit_transform(X_train)
X_test_vec = vec.transform(X_test)
feature_names = vec.get_feature_names_out().tolist()
print('Vocabulary size:', len(feature_names))
Expected output: Sparse matrices X_train_vec and X_test_vec.
Step 8. Train the model
Instantiate the classifier with the Section 2.5 hyperparameters; fit on the training data.
clf.fit(X_train_vec, y_train)
Expected output: Model fitted without error.
Step 9. Predict on the test set
Generate predictions and (where supported) prediction probabilities.
y_pred = clf.predict(X_test_vec)
try:
 y_proba = clf.predict_proba(X_test_vec)
except Exception:
 y_proba = None
Expected output: y_pred array of length n_test with values in the class set.
Step 10. Confusion matrix
Compute and display the confusion matrix as a heatmap.
cm = confusion_matrix(y_test, y_pred, labels=class_indices)
sns.heatmap(cm, annot=True, fmt='d', cmap='Blues',
 xticklabels=class_names,
 yticklabels=class_names)
plt.xlabel('Predicted'); plt.ylabel('True'); plt.show()
Expected output: 2×2 heatmap with mass concentrated on the diagonal.
Step 11. Classification report
Print per-class precision, recall, F1, support.
print(classification_report(y_test, y_pred, target_names=class_names))
Expected output: Per-class metrics plus macro and weighted averages.
Step 12. Overall metrics
Compute and print accuracy, macro-F1, weighted-F1, Cohen's Kappa.
print('Accuracy:', accuracy_score(y_test, y_pred))
print('Macro F1:', f1_score(y_test, y_pred, average='macro'))
print('Weighted F1:', f1_score(y_test, y_pred, average='weighted'))
print('Kappa:', cohen_kappa_score(y_test, y_pred))
Expected output: Four scalar values.
Step 13. Inspect class-conditional statistics
Inspect the classifier's model-specific attributes to understand its decisions.
print('Class priors:', np.exp(clf.class_log_prior_))
print('Feature log-probs shape:', clf.feature_log_prob_.shape)
Expected output: Class priors and per-class feature log-probabilities.
Step 14. Fill in the manuscript
Open the Section 5 manuscript template and replace every [INSERT ...] placeholder with the
values produced above. Save the confusion-matrix heatmap as Figure 1.
Expected output: Manuscript has no remaining [INSERT ...] markers.
7. Experimental Results and Evaluation of the Model
Fill in the tables below with the values produced by the step-by-step implementation in
Section 6. The evaluation is on the held-out test set only.
7.1 Data Split Summary
Item Value
Training samples [INSERT]
Test samples [INSERT]
Number of features [INSERT]
Random seed 42
Stratified by target? Yes
7.2 Confusion Matrix
True \ Pred Ham Spam Row total
Ham [INSERT] [INSERT] [INSERT]
True \ Pred Ham Spam Row total
Spam [INSERT] [INSERT] [INSERT]
Column total [INSERT] [INSERT] [INSERT]
7.3 Per-Class Metrics
Class Precision Recall F1-score Support ROC-AUC
Ham [INSERT] [INSERT] [INSERT] [INSERT] [INSERT]
Spam [INSERT] [INSERT] [INSERT] [INSERT] [INSERT]
Macro average [INSERT] [INSERT] [INSERT] [INSERT] —
Weighted average [INSERT] [INSERT] [INSERT] [INSERT] —
7.4 Overall Performance Summary
Metric Value
Accuracy [INSERT]
Macro F1-score [INSERT]
Weighted F1-score [INSERT]
Cohen's Kappa [INSERT]
Training time (seconds) [INSERT]
Inference time per sample (ms) [INSERT]
Best hyperparameter configuration tried [INSERT]
7.5 Figures
[INSERT FIGURE 1: Confusion matrix heatmap] seaborn.heatmap of
confusion_matrix(y_test, y_pred), annot=True, fmt='d'.
[INSERT FIGURE 2: Class distribution bar chart] Counts of each class in the training set.
[INSERT FIGURE 3 (optional): ROC / precision-recall curve] Use
sklearn.metrics.RocCurveDisplay or PrecisionRecallDisplay.
8. Discussion
[INSERT 2–3 paragraphs discussing the following points:]
• (a) Which classes are most often confused in the confusion matrix, and what feature-level
explanation accounts for the confusion?
• (b) Which features does the Multinomial Naive Bayes rely on most? Inspect the modelspecific attributes (coefficients for logistic regression, feature_importances_ for tree
ensembles, support vectors for SVM, etc.) and rank the top-5 features.
• (c) How does the result compare to a trivial baseline (e.g. always predict the majority class)?
Is the model actually useful?
• (d) Limitations of the current setup: small test set, no cross-validation, no hyperparameter
tuning, no calibration, etc. State each limitation and its likely direction of bias on the result.
• (e) If the result is below expectation, propose two concrete improvements and predict their
effect.
[INSERT DISCUSSION TEXT] Replace this placeholder with the 2–3 paragraphs above.
9. Conclusion and Future Work
[INSERT 1–2 paragraphs as follows:]
• (a) Restate the problem, the dataset, the classifier, and the headline result (accuracy, macroF1) in one sentence.
• (b) State the single most important takeaway the one thing a reader should remember from
this project.
• (c) Outline one or two concrete future-work directions: e.g. try a different classifier family,
add feature engineering, perform stratified k-fold cross-validation, tune hyperparameters via
grid search, address class imbalance via SMOTE, calibrate probabilities via isotonic
regression, or evaluate on a second dataset.
[INSERT CONCLUSION TEXT] Replace this placeholder with the 1–2 paragraphs above
