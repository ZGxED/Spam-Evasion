"""Final UI: attack a spam message live, switch defenses on, and browse every result.

    streamlit run demo/app.py

Models are trained on the seed-42 training split the first time they are used (a few seconds,
then cached), so the app needs nothing but the repo. Result tabs read the files in results/.
"""
import difflib
import html
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import pandas as pd
import streamlit as st

from src import defenses
from src.config import MAIN, PRIMARY_SEED
from src.data import load_sms, top_ham_tokens, top_spam_words
from src.models import spam_score
from src.run_grid import attack_fns, fit_config

R = ROOT / "results"
MODELS = {"nb": "Naive Bayes", "lr": "Logistic Regression", "svm": "Linear SVM"}
CONFIGS = {"base": "No defense", "d1": "D1 normalization", "d2": "D2 adversarial training",
           "d1d2": "D1 + D2"}
ATTACKS = {"none": "No attack", "a1": f"A1 obfuscation (strength {MAIN['a1']})",
           "a2": f"A2 good-word insertion ({MAIN['a2']} words)",
           "a3": f"A3 synonym swap (max {MAIN['a3']} swaps)", "combined": "Combined (A1 → A3 → A2)"}
EXAMPLES = [
    "URGENT! You have won a 1 week FREE membership in our £100,000 Prize Jackpot! "
    "Txt the word: CLAIM to No: 81010",
    "Congratulations! You've been selected to receive a free mobile phone. Call 09061701461 "
    "to claim your prize now. Valid 12hrs only",
    "Hey, are we still on for lunch later? I'll be home by six.",
]

st.set_page_config(page_title="Evasion-Proof Spam Detection", layout="wide")


@st.cache_resource(show_spinner="Downloading WordNet (first start only)...")
def ensure_wordnet():
    """A3 needs WordNet. Hosted runs (Streamlit Community Cloud) start without it."""
    import nltk
    from nltk.corpus import wordnet as wn
    try:
        wn.synsets("test")
    except LookupError:
        nltk.download("wordnet", quiet=True)
        wn.synsets("test")
    return True


ensure_wordnet()


@st.cache_resource(show_spinner=False)
def data():
    X_tr, X_te, y_tr, y_te = load_sms(PRIMARY_SEED)
    return (X_tr, y_tr, top_spam_words(X_tr, y_tr), top_ham_tokens(X_tr, y_tr),
            defenses.training_vocab(X_tr))


@st.cache_resource(show_spinner=False)
def model(name, cfg):
    X_tr, y_tr, spam_w, ham_t, vocab = data()
    return fit_config(name, cfg, PRIMARY_SEED, X_tr, y_tr, spam_w, ham_t, vocab)


def attack(text, name, cfg, which):
    if which == "none":
        return text
    _, _, spam_w, ham_t, _ = data()
    return attack_fns(PRIMARY_SEED, spam_w, ham_t, model(name, cfg))[which]([text])[0]


def diff_html(a, b):
    """Words of b, with the changed or added ones highlighted."""
    aw, bw = a.split(), b.split()
    out = []
    for op, _, _, j1, j2 in difflib.SequenceMatcher(a=aw, b=bw).get_opcodes():
        for w in bw[j1:j2]:
            w = html.escape(w)
            out.append(w if op == "equal" else
                       f"<mark style='background:#fde2c8;border-radius:3px;padding:0 2px'>{w}</mark>")
    return " ".join(out)


def verdict(m, text):
    return "SPAM (blocked)" if m.predict([text])[0] == 1 else "HAM (delivered)"


def show_csv(name, **kw):
    p = R / name
    if p.exists():
        st.dataframe(pd.read_csv(p, **kw), use_container_width=True, hide_index=True)
    else:
        st.info(f"`results/{name}` not found: run the scripts in the README first.")


def show_png(name, caption=""):
    p = R / name
    if p.exists():
        st.image(str(p), caption=caption, use_container_width=True)
    else:
        st.info(f"`results/{name}` not found: run the scripts in the README first.")


# ---- sidebar ---------------------------------------------------------------------
st.sidebar.title("Spam evasion")
name = st.sidebar.selectbox("Model", list(MODELS), format_func=MODELS.get, key="model")
cfg = st.sidebar.radio("Defense", list(CONFIGS), format_func=CONFIGS.get, key="config")
st.sidebar.caption("All models are trained on the seed-42 training split (4,459 messages). "
                   "The attacker targets whichever model you pick (A3 queries it).")

tab_try, tab_res, tab_about = st.tabs(["Try a message", "Results", "About"])

# ---- try a message ---------------------------------------------------------------
with tab_try:
    ex = st.selectbox("Start from an example (or type your own below)", range(len(EXAMPLES)),
                      format_func=lambda i: EXAMPLES[i][:90] + "…", key="example")
    text = st.text_area("Message", EXAMPLES[ex], height=90, key="text")
    which = st.radio("Attack", list(ATTACKS), format_func=ATTACKS.get, horizontal=True, key="attack")

    with st.spinner(f"Training {MODELS[name]} ({CONFIGS[cfg]})… first time only"):
        m = model(name, cfg)
        adv = attack(text, name, cfg, which)

    c1, c2 = st.columns(2)
    for col, title, t in ((c1, "Original", text), (c2, "Sent by the attacker", adv)):
        with col:
            st.markdown(f"**{title}**")
            st.markdown(diff_html(text, t) if t is adv else html.escape(t), unsafe_allow_html=True)
            st.metric(f"{MODELS[name]} · {CONFIGS[cfg]}", verdict(m, t))
            st.caption(f"spam score {spam_score(m, [t])[0]:+.2f} (above 0 = spam)")
    if which in ("a1", "combined") and adv != text:
        st.caption("Highlighted words that look unchanged contain Cyrillic look-alike letters "
                   "(e.g. Latin 'a' replaced by Cyrillic 'а'): identical to a human, a brand-new "
                   "unknown word to the model.")
    if which != "none" and adv == text:
        st.caption("The attack found nothing to change in this message.")

    st.markdown("##### The same attacked message against every defense")
    st.caption("Each column is attacked separately: A3 adapts to the model it attacks.")
    rows = []
    for c in CONFIGS:
        with st.spinner(f"Training {CONFIGS[c]}… first time only"):
            mc = model(name, c)
            a = attack(text, name, c, which)
        rows.append({"Defense": CONFIGS[c], "Verdict": verdict(mc, a),
                     "Spam score": round(float(spam_score(mc, [a])[0]), 2)})
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

# ---- results -----------------------------------------------------------------------
with tab_res:
    s = R / "summary_ci.csv"
    if s.exists():
        S = pd.read_csv(s)
        pick = lambda c, cond: S[(S.model == name) & (S.config == c) & (S.condition == cond)].iloc[0]
        k = st.columns(4)
        k[0].metric("Clean spam recall", f"{pick('base', 'clean').recall_mean:.1%}")
        k[1].metric("Under combined attack", f"{pick('base', 'combined').recall_mean:.1%}")
        k[2].metric("With D1 + D2", f"{pick('d1d2', 'combined').recall_mean:.1%}")
        k[3].metric("Clean accuracy, D1 + D2", f"{pick('d1d2', 'clean').accuracy_mean:.1%}",
                    f"{100 * (pick('d1d2', 'clean').accuracy_mean - pick('base', 'clean').accuracy_mean):+.2f} pts")
        st.caption(f"{MODELS[name]}, mean over 5 seeds. Pick another model in the sidebar.")

    r1, r2, r3, r4, r5 = st.tabs(["Defenses", "Attacks", "Statistics", "Project 21 tables",
                                  "Generalization"])
    with r1:
        show_png("before_after.png", "Spam recall per attack and defense, mean ± 95% CI over 5 seeds")
        show_csv("clean_cost_ci.csv")
    with r2:
        show_png("damage_vs_strength.png", "Spam recall of the base models as attacks get stronger")
        show_png("roc_pr.png")
        st.markdown("**A1 per trick** (strength 1.0)")
        show_csv("a1_tricks_seed42.csv")
        st.markdown("**10 attacked samples per attack**")
        show_csv("attack_samples_seed42.csv")
    with r3:
        st.markdown("**McNemar, base vs each defense** (seed 42 p, Holm-adjusted p, seeds with p < 0.05)")
        show_csv("mcnemar_summary.csv")
        st.markdown("**Every cell, mean and 95% CI over 5 seeds**")
        show_csv("summary_ci.csv")
    with r4:
        show_png(f"cm_{name}.png")
        show_csv("compendium_overall.csv")
        show_csv(f"compendium_{name}_per_class.csv")
        show_csv("top_features.csv")
        show_png("class_distribution.png")
    with r5:
        st.markdown("**Leave-one-attack-out:** D2 trained without the attack it is tested on")
        show_csv("loao_seed42.csv")
        st.markdown("**Duplicate messages removed** (leakage check, seed 42)")
        show_csv("grid_seed42_dedup.csv")

# ---- about -------------------------------------------------------------------------
with tab_about:
    st.markdown("""
### Evasion-Proof Spam Detection
**Question:** how easily can a spammer fool classic text classifiers, and how much can cheap
defenses recover? Extends Project 21 (SMS Spam Detection) of the AI compendium.

- **Models:** Multinomial Naive Bayes, Logistic Regression, Linear SVM (bag-of-words / TF-IDF)
- **Attacks** (change spam only, keep it readable): **A1** obfuscation (`cl4im`, `f.r.e.e`,
  Cyrillic look-alikes), **A2** good-word insertion (append ham words), **A3** synonym swap
  (black-box: queries the model's score)
- **Defenses:** **D1** normalization (undo look-alikes, separators, leet; only into known words),
  **D2** adversarial training (train on attacked copies of training spam)
- **Evaluation:** 5 seeds with 95% confidence intervals, McNemar tests, leave-one-attack-out,
  duplicate-removal check, human meaning check

Details: `attackSpec.md`, `implementationPlan.md`, `notes.md` in the repository.
""")
