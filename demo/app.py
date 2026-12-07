"""Final UI: replay one message against a model's decision line, attack it, defend it.

    streamlit run demo/app.py

Every score, verdict and word push is computed live by the project's own models (trained on the
seed-42 training split the first time they are used, then cached). The Results tab reads the
files in results/, the same ones the paper uses.
"""
import difflib
import html
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import numpy as np
import pandas as pd
import streamlit as st

from src import defenses
from src.config import MAIN, PRIMARY_SEED
from src.data import load_sms, top_ham_tokens, top_spam_words
from src.models import spam_score
from src.run_grid import attack_fns, fit_config

R = ROOT / "results"
MODELS = {"nb": "Naive Bayes", "lr": "Logistic Regression", "svm": "Linear SVM"}
ATTACKS = {"none": "No attack", "a1": "Disguise", "a2": "Good words", "a3": "Synonyms",
           "combined": "All three"}
DEFENSES = {"base": "None", "d1": "Normalize", "d2": "Retrain", "d1d2": "Both"}
# Real messages from the seed-42 test set. Every spam one is caught clean, fooled by "All three",
# and caught again with defense "Both", on all three models. The chat ones stay chat everywhere.
EXAMPLES = {
    "Spam · Prize jackpot": "URGENT! You have won a 1 week FREE membership in our £100,000 Prize "
                            "Jackpot! Txt the word: CLAIM to No: 81010 T&C www.dbuk.net LCCLTD POBOX "
                            "4403LDNW1A7RW18",
    "Spam · £800 prize draw": "URGENT! We are trying to contact U. Todays draw shows that you have won a "
                              "£800 prize GUARANTEED. Call 09050001295 from land line. Claim A21. "
                              "Valid 12hrs only",
    "Spam · Free ringtone": "Get ur 1st RINGTONE FREE NOW! Reply to this msg with TONE. Gr8 TOP 20 tones "
                            "to your phone every week just £1.50 per wk 2 opt out send STOP "
                            "08452810071 16",
    "Spam · Loan offer": "Loan for any purpose £500 - £75,000. Homeowners + Tenants welcome. Have you "
                         "been previously refused? We can still help. Call Free 0800 1956669 or text "
                         "back 'help'",
    "Spam · Final contact": "IMPORTANT MESSAGE. This is a final contact attempt. You have important "
                            "messages waiting out our customer claims dept. Expires 13/4/04. Call "
                            "08717507382 NOW!",
    "Spam · iPod winner": "WIN: We have a winner! Mr. T. Foley won an iPod! More exciting prizes soon, "
                          "so keep an eye on ur mobile or visit www.win-82050.co.uk",
    "Chat · Bread and milk": "Babe, have you got enough money to pick up bread and milk ? And I'll give "
                             "you it back when you get home ?",
    "Chat · Shopping": "Boo what time u get out? U were supposed to take me shopping today. :(",
    "Chat · Missed train": "Kind of. Just missed train cos of asthma attack, nxt one in half hr so "
                           "driving in. not sure where to park.",
}


def load_example():
    """Picking a message in the list replaces the text box (which otherwise keeps its own state)."""
    st.session_state["text"] = EXAMPLES[st.session_state["example"]]


MODEL_TXT = {
    "nb": "Naive Bayes counts the words and adds up how much more typical each one is of spam "
          "than of normal chat. It is our main model.",
    "lr": "Logistic Regression gives every word a learned weight and adds the weights up. "
          "TF-IDF makes rare, telling words count more than common ones.",
    "svm": "A linear SVM also adds up word weights, chosen to keep spam and normal chat as far "
           "apart as possible.",
}
ATTACK_TXT = {
    "none": "Nothing is changed. Pick an attack to see the spammer's move.",
    "a1": f"Disguise ({int(MAIN['a1'] * 100)}% of the known spam words): FREE becomes FRЕE with a "
          "Cyrillic Е, claim becomes cl4im, text becomes t.e.x.t. A person reads the same "
          "word; the model sees a word it has never met and ignores it.",
    "a2": f"Good words: {MAIN['a2']} everyday chat words are added at the end. Each one is "
          "evidence for normal chat, so together they outvote the spam words.",
    "a3": f"Synonyms: up to {MAIN['a3']} words are swapped for synonyms, choosing whichever "
          "lowers the score most. The attacker only sees the score (about 188 tries per message).",
    "combined": "All three in a row: disguise, then synonyms, then good words.",
}
DEFENSE_TXT = {
    "base": "No defense. Pick one to see the filter fight back.",
    "d1": "Normalize: before reading, turn look-alike letters back into Latin, join dotted "
          "letters, undo number-for-letter swaps, but only into words seen in training.",
    "d2": "Retrain: the model also learns from disguised, padded and reworded copies of the "
          "training spam, so those tricks stop working. Test messages are never used.",
    "d1d2": "Both: normalize first, then the retrained model reads the result.",
}

st.set_page_config(page_title="Evasion-Proof Spam Detection", layout="wide",
                   initial_sidebar_state="collapsed")

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@600;800&family=Barlow:wght@400;500;600&display=swap');
:root{--paper:#F3F5F0;--card:#FFFFFF;--ink:#0B1F3A;--soft:#3D4C63;--rule:#D3D9CF;
  --line:#F2C200;--spam:#E4572E;--spamdeep:#B23A17;--ham:#1D6FD1;--hamtint:#E6EEF9;--spamtint:#FBEAE4;
  --ease:cubic-bezier(.34,1.45,.64,1)}
html,body,.stApp,[data-testid="stAppViewContainer"]{background:var(--paper);color:var(--ink)}
.stApp,.stApp p,.stApp li,.stApp label,.stApp input,.stApp textarea,.stApp button{font-family:Barlow,Arial,sans-serif}
.stApp h1,.stApp h2,.stApp h3{font-family:'Barlow Condensed',Arial,sans-serif;color:var(--ink);letter-spacing:.01em}
::selection{background:var(--line);color:var(--ink)}
[data-testid="stHeader"]{background:transparent}
.block-container{padding-top:3.4rem;max-width:1500px}
*:focus-visible{outline:3px solid var(--line)!important;outline-offset:2px}
::-webkit-scrollbar{width:10px;height:10px}::-webkit-scrollbar-thumb{background:#B9C1B3;border-radius:5px}
.bar{background:var(--ink);color:var(--paper);border-radius:10px;padding:14px 22px;display:flex;
  align-items:baseline;gap:18px;flex-wrap:wrap;margin-bottom:6px}
.bar b{font:800 28px/1 'Barlow Condensed',sans-serif;letter-spacing:.03em;text-transform:uppercase}
.bar span{color:#C9D3E3;font-size:16px}
/* radios as pills */
div[role="radiogroup"]{gap:6px;flex-wrap:wrap}
div[role="radiogroup"] label{border:1px solid #B9C1B3;border-radius:999px;padding:5px 14px;background:var(--card);
  margin:0!important;transition:background .2s,color .2s,border-color .2s}
div[role="radiogroup"] label > div > div:first-child:not([data-testid]){display:none}
div[role="radiogroup"] label[data-selected="true"]{background:var(--ink);border-color:var(--ink)}
div[role="radiogroup"] label[data-selected="true"] p{color:#fff!important}
div[role="radiogroup"] label:has(input:focus-visible){outline:3px solid var(--line);outline-offset:2px}
div[role="radiogroup"] label:hover{border-color:var(--ink)}
div[role="radiogroup"] label p{font-weight:600;font-size:15px}
.stTabs [data-baseweb="tab"] p{font:600 18px Barlow,sans-serif}
.stTabs [aria-selected="true"]{color:var(--ink)}
.msg{background:var(--card);border:1px solid var(--rule);border-radius:10px;padding:14px 18px;font-size:19px;line-height:1.6}
.msg .chg{border:2px solid var(--spam);border-radius:999px;padding:0 7px}
.msg .add{border:2px dashed var(--ham);border-radius:999px;padding:0 7px}
.legend{font-size:14px;color:var(--soft);margin:6px 2px 0}
.frames{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:18px;margin-top:6px}
@media (max-width:900px){.frames{grid-template-columns:minmax(0,1fr)}}
.f{background:var(--card);border:1px solid var(--rule);border-radius:12px;padding:14px 16px 16px;
  box-shadow:0 2px 10px rgba(11,31,58,.06)}
.fh{display:flex;justify-content:space-between;align-items:baseline;gap:8px}
.fh h3{margin:0;font:800 22px/1.1 'Barlow Condensed',sans-serif;text-transform:uppercase}
.fh .sc{font-variant-numeric:tabular-nums;font-weight:600;color:var(--soft);white-space:nowrap}
.track{position:relative;height:64px;margin:14px 0 4px;border-radius:8px;
  background:linear-gradient(90deg,var(--hamtint) 50%,var(--spamtint) 50%)}
.tl{position:absolute;left:calc(50% - 2px);top:-7px;bottom:-7px;width:4px;background:var(--line);
  box-shadow:0 0 0 1.5px var(--ink);border-radius:2px}
.dot{position:absolute;top:18px;width:28px;height:28px;margin-left:-14px;border-radius:50%;
  background:var(--ink);border:4px solid #fff;box-shadow:0 2px 6px rgba(11,31,58,.35);
  animation:slide .4s var(--ease) both}
@keyframes slide{from{left:50%}}
.ends{display:flex;justify-content:space-between;font-size:13px;color:var(--soft)}
.ban{margin-top:12px;padding:7px 12px;border-radius:6px;font:800 28px/1.1 'Barlow Condensed',sans-serif;
  letter-spacing:.04em;color:#fff;animation:stamp .4s var(--ease) both}
.ban.spam{background:var(--spam)}.ban.ham{background:var(--ham)}
.ban small{font:600 16px Barlow,sans-serif;letter-spacing:0;opacity:.95}
@keyframes stamp{from{opacity:0;transform:scale(1.08)}}
.why{font-size:16px;line-height:1.45;color:var(--soft);margin:10px 0 0;min-height:4.4em}
.ev{margin-top:12px;border-top:1px solid var(--rule);padding-top:10px}
.ev h4{margin:0 0 6px;font:600 15px Barlow,sans-serif;color:var(--ink)}
.er{display:grid;grid-template-columns:7.5em minmax(0,1fr) 3.2em;align-items:center;gap:8px;font-size:15px;height:26px}
.er .w{overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font-weight:600}
.er .v{text-align:right;font-variant-numeric:tabular-nums;color:var(--soft);font-size:14px}
.axis{position:relative;height:14px}
.axis:before{content:"";position:absolute;left:50%;top:-4px;bottom:-4px;width:1px;background:#9AA59A}
.b{position:absolute;top:0;height:14px;border-radius:3px;transform-origin:left;animation:grow .4s ease-out both}
.b.s{left:50%;background:var(--spam)}.b.h{right:50%;background:var(--ham);transform-origin:right}
@keyframes grow{from{transform:scaleX(0)}}
.ign{font-size:14px;color:var(--soft);margin-top:8px}
.ign b{color:var(--spamdeep)}
.empty{display:flex;align-items:center;justify-content:center;text-align:center;min-height:300px;
  color:var(--soft);font-size:17px;border:2px dashed var(--rule);border-radius:12px;padding:24px}
.how{display:grid;grid-template-columns:9em minmax(0,1fr);gap:10px 22px;margin-top:22px;
  border-top:2px solid var(--ink);padding-top:16px}
.how dt{font:800 20px/1.3 'Barlow Condensed',sans-serif;text-transform:uppercase}
.how dd{margin:0;font-size:17px;line-height:1.5;max-width:75ch}
.rec{display:grid;grid-template-columns:14em minmax(0,1fr);gap:16px;align-items:center;margin:14px 0}
.rec .n{font:800 24px 'Barlow Condensed',sans-serif;text-transform:uppercase}
.rb{display:flex;align-items:center;gap:10px;height:26px;font-weight:600;font-variant-numeric:tabular-nums}
.rb i{display:block;height:20px;border-radius:0 4px 4px 0;transform-origin:left;animation:grow .4s ease-out both}
.k{display:flex;gap:22px;flex-wrap:wrap;font-size:15px;color:var(--soft);margin:4px 0 8px}
.k span:before{content:"";display:inline-block;width:14px;height:14px;border-radius:3px;margin-right:6px;vertical-align:-2px;background:var(--c)}
.find{font-size:18px;line-height:1.55;max-width:80ch}
.find li{margin-bottom:8px}
@media (prefers-reduced-motion:reduce){.dot,.ban,.b,.rb i{animation:none!important}}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)


# ---- data and models ---------------------------------------------------------------------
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


@st.cache_resource(show_spinner=False)
def data():
    X_tr, X_te, y_tr, y_te = load_sms(PRIMARY_SEED)
    return (X_tr, y_tr, top_spam_words(X_tr, y_tr), top_ham_tokens(X_tr, y_tr),
            defenses.training_vocab(X_tr))


@st.cache_resource(show_spinner=False)
def model(name, cfg):
    X_tr, y_tr, spam_w, ham_t, vocab = data()
    return fit_config(name, cfg, PRIMARY_SEED, X_tr, y_tr, spam_w, ham_t, vocab)


@st.cache_resource(show_spinner=False)
def scale(name, cfg):
    """Typical size of a confident score for this model: sets how far the marker can travel."""
    return float(np.percentile(np.abs(spam_score(model(name, cfg), data()[0])), 90)) or 1.0


def attack(text, name, cfg, which):
    if which == "none":
        return text
    _, _, spam_w, ham_t, _ = data()
    return attack_fns(PRIMARY_SEED, spam_w, ham_t, model(name, cfg))[which]([text])[0]


def pushes(m, text):
    """Score = start + sum of one push per known word. -> (start, {word: push}, ignored words)."""
    vec, clf = m.named_steps["vec"], m.named_steps["clf"]
    x = vec.transform([text]).tocoo()
    names = vec.get_feature_names_out()
    if hasattr(clf, "feature_log_prob_"):
        w = clf.feature_log_prob_[1] - clf.feature_log_prob_[0]
        start = float(clf.class_log_prior_[1] - clf.class_log_prior_[0])
    else:
        w, start = clf.coef_[0], float(clf.intercept_[0])
    push = {names[j]: float(v * w[j]) for j, v in zip(x.col, x.data)}
    vocab = vec.vocabulary_
    ignored = list(dict.fromkeys(t for t in vec.build_analyzer()(text) if t not in vocab))
    return start, push, ignored


def changes(a, b):
    """-> (replaced pairs, added words) between two messages, word by word."""
    aw, bw = a.split(), b.split()
    rep, add = [], []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(a=aw, b=bw).get_opcodes():
        if op == "replace":
            rep += list(zip(aw[i1:i2], bw[j1:j2]))
        elif op == "insert":
            add += bw[j1:j2]
    return rep, add


def marked(a, b):
    """Words of b, with changed words circled and added words dashed."""
    aw, bw = a.split(), b.split()
    out = []
    for op, _, _, j1, j2 in difflib.SequenceMatcher(a=aw, b=bw).get_opcodes():
        cls = {"equal": None, "insert": "add"}.get(op, "chg")
        out += [f"<span class='{cls}'>{html.escape(w)}</span>" if cls else html.escape(w)
                for w in bw[j1:j2]]
    return " ".join(out)


def is_disguise(old, new):
    """A1 changes letters inside a word (look-alikes, leet, separators); A3 swaps whole words."""
    if any(ord(c) > 127 for c in new):
        return True
    return new.lower() != old.lower() and any(c in new for c in ".@$!0134-_*")


def listing(words, n=3):
    words = [f"“{html.escape(w)}”" for w in words[:n]]
    return ", ".join(words[:-1]) + (" and " if len(words) > 1 else "") + words[-1] if words else ""


# ---- rendering ---------------------------------------------------------------------------
def frame(title, score, sc, spam, label, why, ev, delay):
    pos = 50 + 44 * math.tanh(score / sc)
    start, push, ignored = ev
    top = sorted(push.items(), key=lambda kv: -abs(kv[1]))[:6]
    mx = max([abs(v) for _, v in top] + [1e-9])
    rows = "".join(
        f"<div class='er'><span class='w' title='{html.escape(k)}'>{html.escape(k)}</span>"
        f"<div class='axis'><i class='b {'s' if v > 0 else 'h'}' style='width:{48 * abs(v) / mx:.1f}%;"
        f"animation-delay:{delay + .15 + i * .05:.2f}s'></i></div><span class='v'>{v:+.2f}</span></div>"
        for i, (k, v) in enumerate(top))
    ign = (f"<div class='ign'>Ignored, never seen in training: <b>{listing(ignored, 4)}</b></div>"
           if ignored else "")
    return f"""<div class="f"><div class="fh"><h3>{title}</h3><span class="sc">score {score:+.2f}</span></div>
<div class="track" role="img" aria-label="Score {score:+.2f}; the line is 0">
<div class="tl"></div><div class="dot" style="left:{pos:.1f}%;animation-delay:{delay:.2f}s"></div></div>
<div class="ends"><span>← normal chat</span><span>decision line</span><span>spam →</span></div>
<div class="ban {'spam' if spam else 'ham'}" style="animation-delay:{delay + .3:.2f}s">
{'SPAM' if spam else 'HAM'} <small>{label}</small></div>
<p class="why">{why}</p>
<div class="ev"><h4>Biggest pushes <span style='font-weight:400;color:var(--soft)'>· starting value {start:+.2f}</span></h4>{rows or "<div class='ign'>No known words.</div>"}{ign}</div></div>"""


def empty(text):
    return f"<div class='empty'><p style='margin:0;max-width:24ch'>{text}</p></div>"


ensure_wordnet()

st.html("<div class='bar'><b>Evasion-Proof Spam Detection</b>"
        "<span>Can small, readable edits fool a spam filter? Every score below is computed live "
        "by our trained models.</span></div>")

tab_play, tab_res, tab_about = st.tabs(["Replay", "Results", "About"])

# ---- replay ------------------------------------------------------------------------------
with tab_play:
    left, right = st.columns([1, 3.1], gap="large")
    with left:
        st.session_state.setdefault("example", next(iter(EXAMPLES)))
        st.session_state.setdefault("text", EXAMPLES[st.session_state["example"]])
        st.selectbox("Message", list(EXAMPLES), key="example", on_change=load_example)
        text = st.text_area("Edit it or type your own", height=150, key="text")
        name = st.selectbox("Model", list(MODELS), format_func=MODELS.get, key="model")
        which = st.radio("Spammer's attack", list(ATTACKS), format_func=ATTACKS.get, horizontal=True,
                         key="attack")
        cfg = st.radio("Filter's defense", list(DEFENSES), format_func=DEFENSES.get,
                       index=3, horizontal=True, key="config")

    with st.spinner(f"Training {MODELS[name]} (first time only, a few seconds)…"):
        mb, md = model(name, "base"), model(name, cfg)
        adv = attack(text, name, "base", which)
        adv_d = attack(text, name, cfg, which) if cfg != "base" else adv

    s0, s1 = float(spam_score(mb, [text])[0]), float(spam_score(mb, [adv])[0])
    v0, v1 = s0 > 0, s1 > 0
    s2 = float(spam_score(md, [adv_d])[0]) if cfg != "base" else None
    v2 = s2 > 0 if s2 is not None else None
    st.session_state["verdicts"] = ["SPAM" if v else "HAM" for v in (v0, v1, v2) if v is not None]

    e0, e1 = pushes(mb, text), pushes(mb, adv)
    top_spam = [k for k, v in sorted(e0[1].items(), key=lambda kv: -kv[1]) if v > 0][:3]
    why0 = (f"Strongest spam clues: {listing(top_spam)}. They push the score past the line."
            if v0 else "Few spam clues here: the score stays on the normal-chat side.")

    rep, add = changes(text, adv)
    dis = [n for o, n in rep if is_disguise(o, n)]
    syn = [(o, n) for o, n in rep if not is_disguise(o, n)]
    parts = []
    if dis:
        parts.append(f"disguised {listing(dis)}")
    if syn:
        parts.append("swapped " + ", ".join(f"“{html.escape(o)}” for “{html.escape(n)}”" for o, n in syn[:2]))
    if add:
        parts.append(f"added {len(add)} chat words")
    if which == "none":
        why1 = "No attack selected: the message is unchanged."
    elif not parts:
        why1 = "The attack found nothing worth changing in this message."
    else:
        moved = "crossed the line" if v0 and not v1 else "did not cross the line" if v0 else "stays on the chat side"
        why1 = f"The spammer {'; '.join(parts)}. The score went from {s0:+.1f} to {s1:+.1f}: it {moved}."

    with right:
        legend = ("<div class='legend'>Solid circle: changed word (some look identical but use "
                  "Cyrillic letters). Dashed: added word.</div>" if adv != text else "")
        st.html(f"<div class='msg'>{marked(text, adv)}</div>{legend}")
        f1 = frame("1 · Original", s0, scale(name, "base"), v0,
                   "caught" if v0 else "delivered", why0, e0, 0)
        f2 = frame("2 · Attacked", s1, scale(name, "base"), v1,
                   "caught anyway" if v1 else ("fooled" if v0 else "delivered"), why1, e1, .5)
        if cfg == "base":
            f3 = empty("No defense selected.<br>Pick <b>Normalize</b>, <b>Retrain</b> or <b>Both</b> "
                       "to see the filter fight back.")
        else:
            e2 = pushes(md, adv_d)
            known = md.named_steps["vec"].vocabulary_
            plain = set(mb.named_steps["vec"].build_analyzer()(adv_d))
            restored = [t for t in dict.fromkeys(md.named_steps["vec"].build_analyzer()(adv_d))
                        if t not in plain and t in known]
            bits = []
            if cfg in ("d1", "d1d2") and restored:
                bits.append(f"Normalize turned disguised words back into {listing(restored)}.")
            elif cfg in ("d1", "d1d2"):
                bits.append("Normalize found no disguised words to undo.")
            if cfg in ("d2", "d1d2"):
                bits.append("Retraining taught the model that padded, reworded spam is still spam.")
            if adv_d != adv:
                bits.append("The attack was re-run against this model, as a real spammer would.")
            f3 = frame("3 · Defended", s2, scale(name, cfg), v2,
                       ("caught again" if v2 and not v1 else "caught") if v2 else "still fooled",
                       " ".join(bits), e2, 1.0)
        st.html(f"<div class='frames'>{f1}{f2}{f3}</div>")
        st.html(f"""<dl class="how">
<dt>The score</dt><dd>The model adds a starting value and one push per word it knows. Above the
yellow line (0) it blocks the message as spam; below, it delivers it. The bars show the six biggest
pushes: orange toward spam, blue toward normal chat. Words it never saw in training push nothing.</dd>
<dt>{MODELS[name]}</dt><dd>{MODEL_TXT[name]}</dd>
<dt>The attack</dt><dd>{ATTACK_TXT[which]}</dd>
<dt>The defense</dt><dd>{DEFENSE_TXT[cfg]}</dd></dl>""")

# ---- results -----------------------------------------------------------------------------
def show_csv(fname, **kw):
    p = R / fname
    if p.exists():
        st.dataframe(pd.read_csv(p, **kw), use_container_width=True, hide_index=True)
    else:
        st.info(f"`results/{fname}` is missing: run the scripts in the README to create it.")


def show_png(fname, caption=""):
    p = R / fname
    if p.exists():
        st.image(str(p), caption=caption, use_container_width=True)
    else:
        st.info(f"`results/{fname}` is missing: run the scripts in the README to create it.")


with tab_res:
    st.markdown("## What we found, over 5 random splits")
    S = pd.read_csv(R / "summary_ci.csv") if (R / "summary_ci.csv").exists() else None
    if S is None:
        st.info("`results/summary_ci.csv` is missing: run `python scripts/stats_ci.py`.")
    else:
        get = lambda m, c, cond, col="recall_mean": float(
            S[(S.model == m) & (S.config == c) & (S.condition == cond)][col].iloc[0])
        bars = ["<div class='k'><span style='--c:#8A93A3'>Clean, no defense</span>"
                "<span style='--c:var(--spam)'>All three attacks, no defense</span>"
                "<span style='--c:var(--ham)'>All three attacks, both defenses</span></div>"]
        for i, m in enumerate(MODELS):
            vals = [(get(m, "base", "clean"), "#8A93A3"), (get(m, "base", "combined"), "var(--spam)"),
                    (get(m, "d1d2", "combined"), "var(--ham)")]
            rows = "".join(f"<div class='rb'><i style='width:{70 * v:.1f}%;background:{c};"
                           f"animation-delay:{i * .15 + j * .08:.2f}s'></i>{v:.0%}</div>"
                           for j, (v, c) in enumerate(vals))
            bars.append(f"<div class='rec'><span class='n'>{MODELS[m]}</span><div>{rows}</div></div>")
        st.html("".join(bars) + "<div class='legend'>Share of spam caught (spam recall), mean of "
                "5 random train/test splits.</div>")

        loao = pd.read_csv(R / "loao_seed42.csv") if (R / "loao_seed42.csv").exists() else None
        cc = pd.read_csv(R / "clean_cost_ci.csv") if (R / "clean_cost_ci.csv").exists() else None
        lines = [
            f"<li><b>Small edits break all three models.</b> Clean, they catch "
            f"{min(get(m, 'base', 'clean') for m in MODELS):.0%}–{max(get(m, 'base', 'clean') for m in MODELS):.0%} "
            f"of spam; after all three attacks only {min(get(m, 'base', 'combined') for m in MODELS):.0%}–"
            f"{max(get(m, 'base', 'combined') for m in MODELS):.0%}.</li>",
            f"<li><b>Good words are the strongest single attack</b>, worst on Naive Bayes "
            f"({get('nb', 'base', 'a2'):.0%} caught), because it adds up evidence word by word.</li>",
            f"<li><b>Both defenses together win most of it back:</b> "
            f"{min(get(m, 'd1d2', 'combined') for m in MODELS):.0%}–{max(get(m, 'd1d2', 'combined') for m in MODELS):.0%} "
            "caught under all three attacks, significant in every split (McNemar test).</li>"]
        if loao is not None:
            q = lambda v: float(loao[(loao.model == "lr") & (loao.held_out == "a2") & (loao.variant == v)
                                     & (loao.condition == "a2")].recall.iloc[0])
            lines.append(f"<li><b>Limit 1, new tricks:</b> retrained without the good-words attack, "
                         f"Logistic Regression catches {q('d2_loao'):.0%} of it instead of {q('base'):.0%}. "
                         "Retraining protects only against attacks it has seen.</li>")
        if cc is not None:
            nb = cc[(cc.model == "nb") & (cc.config == "d1d2")].iloc[0]
            lines.append(f"<li><b>Limit 2, a price:</b> with both defenses Naive Bayes is "
                         f"{abs(100 * nb.clean_cost_mean):.1f} points less accurate on normal traffic "
                         f"(± {100 * nb.clean_cost_ci:.1f}). Logistic Regression and the SVM lose nothing.</li>")
        st.html(f"<ul class='find'>{''.join(lines)}</ul>")

    st.markdown("### Full evidence")
    with st.expander("Every model, defense and attack (mean and 95% confidence interval)"):
        show_png("before_after.png", "Spam recall per attack and defense, mean ± 95% CI over 5 seeds")
        show_csv("summary_ci.csv")
        show_csv("clean_cost_ci.csv")
    with st.expander("Attacks: strength, per trick, real samples"):
        show_png("damage_vs_strength.png", "Spam recall of the undefended models as attacks get stronger")
        show_csv("a1_tricks_seed42.csv")
        show_csv("attack_samples_seed42.csv")
    with st.expander("Statistics: McNemar tests, Holm-corrected"):
        show_csv("mcnemar_summary.csv")
    with st.expander("Baseline tables: confusion matrices, per-class metrics, top words"):
        mname = st.radio("Model", list(MODELS), format_func=MODELS.get, horizontal=True, key="res_model")
        show_png(f"cm_{mname}.png")
        show_csv(f"compendium_{mname}_per_class.csv")
        show_csv("compendium_overall.csv")
        show_csv("top_features.csv")
        show_png("roc_pr.png")
        show_png("class_distribution.png")
    with st.expander("Checks: leave-one-attack-out and duplicates removed"):
        show_csv("loao_seed42.csv")
        show_csv("grid_seed42_dedup.csv")

# ---- about -------------------------------------------------------------------------------
with tab_about:
    st.markdown("""
## About this project
**Question:** how easily can a spammer fool classic text classifiers with small, readable edits,
and how much can cheap defenses recover? It starts from a standard Naive Bayes SMS spam filter and
extends it with attacks, defenses and two more models.

- **Data:** the SMS Spam Collection, 5,574 messages, 13.4% spam, stratified 80/20 split.
- **Models:** Multinomial Naive Bayes, Logistic Regression, linear SVM, on bag-of-words features.
- **Attacks** change spam only and keep it readable: disguise (A1), good words (A2), synonyms (A3).
- **Defenses:** normalize (D1) and retrain on attacked copies of training spam (D2).
- **Evaluation:** 5 random splits with 95% confidence intervals, McNemar tests,
  leave-one-attack-out, a duplicate check and a human meaning check.

**Team:** Abdullah Zain, Mohammed Saeed, Yahya Kahilo, Omar Hamdy, Kareem Atif.  
Arab Academy for Science, Technology and Maritime Transport (AASTMT), supervised by Prof. Mohamed Elhamahmy.

The code, notebook and paper are in the repository: `README.md` is the starting point.
""")
