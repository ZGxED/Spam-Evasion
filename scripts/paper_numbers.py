"""Generate every number and table the paper uses, from results/ only (P5).

    python scripts/paper_numbers.py

-> paper/generated/numbers.tex   \\newcommand macros (e.g. \\NBAcc, \\RecCombBaseNB)
-> paper/generated/tab_*.tex     tables included by paper/main.tex
-> paper/figures/*.png           copies of the figures, so paper/ can be uploaded to Overleaf alone
Never type a number into main.tex: add a macro here instead.
"""
import csv
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import numpy as np
import pandas as pd

from src.config import CONDITIONS, MAIN, MODEL_NAMES
from src.data import load_sms

R = ROOT / "results"
G = ROOT / "paper" / "generated"
F = ROOT / "paper" / "figures"
G.mkdir(parents=True, exist_ok=True)
F.mkdir(parents=True, exist_ok=True)

MODEL_TEX = {"nb": "NB", "lr": "LR", "svm": "SVM"}
CFG_TEX = {"base": "None", "d1": "D1", "d2": "D2", "d1d2": "D1+D2"}
COND_TEX = {"clean": "Clean", "a1": "A1", "a2": "A2", "a3": "A3", "combined": "Comb."}
macros = {}


def mac(name, value):
    assert name.isalpha(), name
    macros[name] = value


pct = lambda x, d=1: f"{100 * x:.{d}f}\\%"
f3 = lambda x: f"{x:.3f}"
f4 = lambda x: f"{x:.4f}"


def pfmt(p):
    if p < 1e-4:
        e = int(np.floor(np.log10(p)))
        return f"$<10^{{{e + 1}}}$"
    return f"{p:.3f}" if p >= 0.001 else f"{p:.4f}"


def table(name, header, rows, align, caption=None):
    lines = [f"\\begin{{tabular}}{{{align}}}", "\\toprule", " & ".join(header) + " \\\\", "\\midrule"]
    for r in rows:
        lines.append("\\midrule" if r == "MID" else " & ".join(str(c) for c in r) + " \\\\")
    lines += ["\\bottomrule", "\\end{tabular}"]
    (G / f"tab_{name}.tex").write_text("\n".join(lines) + "\n")


# ---- dataset ------------------------------------------------------------------------
eda = pd.read_csv(R / "eda.csv").set_index("label")
mac("NMsgs", f"{int(eda.loc['all', 'messages']):,}")
mac("NSpam", f"{int(eda.loc['spam', 'messages']):,}")
mac("NHam", f"{int(eda.loc['ham', 'messages']):,}")
mac("SpamShare", pct(eda.loc["spam", "share"]))
mac("NDup", f"{int(eda.loc['all', 'duplicates']):,}")
mac("AvgWordsSpam", f"{eda.loc['spam', 'avg_words']:.1f}")
mac("AvgWordsHam", f"{eda.loc['ham', 'avg_words']:.1f}")
with open(ROOT / "data" / "SMSSpamCollection", encoding="utf-8") as fh:
    mac("TemplateRows", f"{len(pd.read_csv(fh, sep=chr(9), header=None)):,}")
X_tr, X_te, y_tr, y_te = load_sms(42)
seen = set(X_tr)
mac("NOverlapTest", str(sum(t in seen for t in X_te)))
mac("NOverlapSpam", str(sum(t in seen for t, l in zip(X_te, y_te) if l == 1)))
split = pd.read_csv(R / "compendium_split.csv").set_index("model")
mac("NTrain", f"{int(split.loc['nb', 'train_samples']):,}")
mac("NTest", f"{int(split.loc['nb', 'test_samples']):,}")
mac("NFeat", f"{int(split.loc['nb', 'n_features']):,}")

# ---- Project 21 tables -----------------------------------------------------------------
ov = pd.read_csv(R / "compendium_overall.csv").set_index("model")
for m in MODEL_NAMES:
    T = MODEL_TEX[m]
    mac(f"{T}Acc", f4(ov.loc[m, "accuracy"]))
    mac(f"{T}MacroF", f4(ov.loc[m, "macro_f1"]))
    mac(f"{T}Kappa", f4(ov.loc[m, "kappa"]))
    pc = pd.read_csv(R / f"compendium_{m}_per_class.csv").set_index("class")
    mac(f"{T}AUC", f4(pc.loc["Spam", "roc_auc"]))
    mac(f"{T}SpamRecall", f4(pc.loc["Spam", "recall"]))
    mac(f"{T}SpamPrec", f4(pc.loc["Spam", "precision"]))
mac("MajAcc", f4(ov.loc["majority_baseline", "accuracy"]))
mac("MajMacroF", f4(ov.loc["majority_baseline", "macro_f1"]))
mac("NBTrainMs", f"{1000 * ov.loc['nb', 'train_time_s']:.0f}")
mac("NBInferUs", f"{1000 * ov.loc['nb', 'inference_ms_per_sample']:.1f}")

cm = pd.read_csv(R / "compendium_nb_confusion.csv", index_col=0)
table("nb_confusion", ["True $\\backslash$ Pred", "Ham", "Spam", "Row total"],
      [[i] + [int(v) for v in cm.loc[i]] for i in cm.index], "lrrr")
pc = pd.read_csv(R / "compendium_nb_per_class.csv")
table("nb_per_class", ["Class", "Precision", "Recall", "F1", "Support", "ROC-AUC"],
      [[r["class"], f4(r.precision), f4(r.recall), f4(r.f1), int(r.support),
        "--" if pd.isna(r.roc_auc) else f4(r.roc_auc)] for _, r in pc.iterrows()], "lrrrrr")
rows = []
for m in MODEL_NAMES + ["majority_baseline"]:
    r = ov.loc[m]
    name = MODEL_TEX.get(m, "Majority")
    rows.append([name, f4(r.accuracy), f4(r.macro_f1), f4(r.weighted_f1), f4(r.kappa),
                 "--" if pd.isna(r.train_time_s) else f"{1000 * r.train_time_s:.0f}",
                 "--" if pd.isna(r.inference_ms_per_sample) else f"{1000 * r.inference_ms_per_sample:.1f}"])
table("overall", ["Model", "Acc.", "Macro F1", "Wt. F1", "$\\kappa$", "Train (ms)", "Infer ($\\mu$s)"],
      rows, "lrrrrrr")

feats = pd.read_csv(R / "top_features.csv")
rows = []
for side in ("spam", "ham"):
    for k in range(1, 6):
        rows.append([side.capitalize() if k == 1 else "", k] +
                    [feats[(feats.model == m) & (feats.side == side) & (feats["rank"] == k)]
                     .feature.iloc[0] for m in MODEL_NAMES])
    if side == "spam":
        rows.append("MID")
table("top_features", ["Class", "\\#", "NB", "LR", "SVM"],
      [[str(c).replace("_", "\\_") for c in r] if r != "MID" else r for r in rows], "lrlll")

cv = pd.read_csv(R / "decision_q2_cv.csv", dtype={"C": str, "alpha": str}, keep_default_na=False)
cv = cv[cv.variant == "current"]
cv["C"] = cv.C.str.replace(r"\.0$", "", regex=True)
rows = []
for m, keys in (("nb", ["alpha"]), ("lr", ["C", "class_weight"]), ("svm", ["C", "class_weight"])):
    d = cv[cv.model == m].sort_values("f1", ascending=False)
    for _, r in d.head(3).iterrows():
        setting = ", ".join(f"{k}={r[k]}" for k in keys).replace("_", "\\_").replace("None", "none")
        rows.append([MODEL_TEX[m], setting, f"{r.f1:.3f} $\\pm$ {r.f1_std:.3f}", f3(r.recall)])
table("cv", ["Model", "Setting", "CV spam F1", "CV recall"], rows, "lllr")
lr_spec = cv[(cv.model == "lr") & (cv.C == "1") & (cv.class_weight == "None")].iloc[0]
lr_new = cv[(cv.model == "lr") & (cv.C == "10") & (cv.class_weight == "balanced")].iloc[0]
mac("LRSpecCVRecall", f3(lr_spec.recall))
mac("LRSpecCVF", f3(lr_spec.f1))
mac("LRNewCVF", f3(lr_new.f1))
q1 = pd.read_csv(R / "decision_q1_strip_punct.csv").groupby(["model", "variant"]).recall.mean()
mac("PunctDeleteLRDrop", f"{100 * (q1['lr', 'current'] - q1['lr', 'strip_delete']):.1f}")

# ---- main results (5 seeds) ----------------------------------------------------------------
S = pd.read_csv(R / "summary_ci.csv").set_index(["model", "config", "condition"])
rows = []
for m in MODEL_NAMES:
    for c in ("base", "d1", "d2", "d1d2"):
        cells = []
        for cond in CONDITIONS:
            mean, ci = S.loc[(m, c, cond), "recall_mean"], S.loc[(m, c, cond), "recall_ci"]
            cells.append(f"{mean:.3f}\\,{{\\scriptsize$\\pm${ci:.3f}}}")
        acc = S.loc[(m, c, "clean"), "accuracy_mean"]
        rows.append([MODEL_TEX[m] if c == "base" else "", CFG_TEX[c]] + cells + [f3(acc)])
    if m != MODEL_NAMES[-1]:
        rows.append("MID")
table("main", ["Model", "Defense"] + [COND_TEX[c] for c in CONDITIONS] + ["Clean acc."], rows,
      "llrrrrrr")
for m in MODEL_NAMES:
    T = MODEL_TEX[m]
    for c, cn in (("base", "Base"), ("d1", "DOne"), ("d2", "DTwo"), ("d1d2", "DBoth")):
        for cond, kn in (("clean", "Clean"), ("a1", "AOne"), ("a2", "ATwo"), ("a3", "AThree"),
                         ("combined", "Comb")):
            mac(f"Rec{kn}{cn}{T}", f3(S.loc[(m, c, cond), "recall_mean"]))
        mac(f"Acc{cn}{T}", pct(S.loc[(m, c, "clean"), "accuracy_mean"], 2))
    mac(f"ASRComb{T}", pct(S.loc[(m, "base", "combined"), "asr_mean"]))

cost = pd.read_csv(R / "clean_cost_ci.csv").set_index(["model", "config"])
rows = []
for m in MODEL_NAMES:
    rows.append([MODEL_TEX[m]] + [f"{100 * cost.loc[(m, c), 'clean_cost_mean']:+.2f} $\\pm$ "
                                  f"{100 * cost.loc[(m, c), 'clean_cost_ci']:.2f}"
                                  for c in ("d1", "d2", "d1d2")])
table("clean_cost", ["Model", "D1", "D2", "D1+D2"], rows, "lrrr")
mac("NBCleanCost", f"{100 * cost.loc[('nb', 'd1d2'), 'clean_cost_mean']:.2f}")
mac("NBCleanCostCI", f"{100 * cost.loc[('nb', 'd1d2'), 'clean_cost_ci']:.2f}")

mc = pd.read_csv(R / "mcnemar_summary.csv")
d = mc[mc.config == "d1d2"]
rows = []
for m in MODEL_NAMES:
    for i, (_, r) in enumerate(d[d.model == m].iterrows()):
        rows.append([MODEL_TEX[m] if i == 0 else "", COND_TEX[r.condition],
                     int(r.base_right_def_wrong), int(r.base_wrong_def_right), pfmt(r.p_seed42),
                     pfmt(r.p_seed42_holm), f"{int(r.seeds_p_lt_005)}/5"])
    if m != MODEL_NAMES[-1]:
        rows.append("MID")
table("mcnemar", ["Model", "Cond.", "$b$", "$c$", "$p$ (s42)", "$p_\\text{Holm}$", "Seeds"], rows,
      "llrrrrr")
nbclean = d[(d.model == "nb") & (d.condition == "clean")].iloc[0]
mac("NBCleanMcB", str(int(nbclean.base_right_def_wrong)))
mac("NBCleanMcC", str(int(nbclean.base_wrong_def_right)))
mac("NBCleanMcHolm", pfmt(nbclean.p_seed42_holm))
mac("NMcTests", str(len(mc)))
mac("NCombSig", str(int((mc[mc.condition == 'combined'].seeds_p_lt_005 == 5).sum())))

# ---- strength, A3 cost, tricks, LOAO, dedup --------------------------------------------------
dvs = pd.read_csv(R / "damage_vs_strength.csv").set_index(["model", "attack", "strength"])
mac("NBRecATwoTwenty", f3(dvs.loc[("nb", "a2", 20.0), "recall"]))
mac("NBRecAOneFull", f3(dvs.loc[("nb", "a1", 1.0), "recall"]))
mac("SVMRecAOneFull", f3(dvs.loc[("svm", "a1", 1.0), "recall"]))
mac("LRRecAOneFull", f3(dvs.loc[("lr", "a1", 1.0), "recall"]))
mac("SVMRecAThreeThree", f3(dvs.loc[("svm", "a3", 3.0), "recall"]))
q = pd.read_csv(R / "a3_queries_seed42.csv")
mac("AThreeQueries", f"{q.queries_per_message.mean():.0f}")
mac("AOneMain", str(MAIN["a1"]))
mac("ATwoMain", str(MAIN["a2"]))
mac("AThreeMain", str(MAIN["a3"]))

tr = pd.read_csv(R / "a1_tricks_seed42.csv").set_index(["model", "config", "trick"])
rows = []
for m in MODEL_NAMES:
    rows.append([MODEL_TEX[m]] + [f"{tr.loc[(m, 'base', t), 'recall']:.3f} $\\to$ "
                                  f"{tr.loc[(m, 'd1', t), 'recall']:.3f}"
                                  for t in ("leet", "separator", "homoglyph")])
table("tricks", ["Model", "Leet", "Separator", "Homoglyph"], rows, "lrrr")

lo = pd.read_csv(R / "loao_seed42.csv")
lo = lo[lo.condition != "clean"].set_index(["model", "held_out", "variant"]).recall
rows = []
for m in MODEL_NAMES:
    for i, h in enumerate(("a1", "a2", "a3")):
        rows.append([MODEL_TEX[m] if i == 0 else "", COND_TEX[h], f3(lo[(m, h, "base")]),
                     f3(lo[(m, h, "d2_loao")]), f3(lo[(m, h, "d2_all")])])
    if m != MODEL_NAMES[-1]:
        rows.append("MID")
table("loao", ["Model", "Held out", "No defense", "D2 w/o it", "D2 with it"], rows, "llrrr")
for m in MODEL_NAMES:
    mac(f"LoaoATwoBase{MODEL_TEX[m]}", f3(lo[(m, "a2", "base")]))
    mac(f"LoaoATwoHeld{MODEL_TEX[m]}", f3(lo[(m, "a2", "d2_loao")]))
    mac(f"LoaoATwoAll{MODEL_TEX[m]}", f3(lo[(m, "a2", "d2_all")]))

dd = pd.read_csv(R / "grid_seed42_dedup.csv").set_index(["model", "config", "condition"])
og = pd.read_csv(R / "grid_seed42.csv").set_index(["model", "config", "condition"])
rows = []
for m in MODEL_NAMES:
    rows.append([MODEL_TEX[m]] + [f"{og.loc[(m, c, k), 'recall']:.3f} / {dd.loc[(m, c, k), 'recall']:.3f}"
                                  for c, k in (("base", "clean"), ("base", "combined"), ("d1d2", "combined"))])
table("dedup", ["Model", "Clean", "Comb., none", "Comb., D1+D2"], rows, "lrrr")
from src.data import load_sms as _ls
Xd, Xtd, _, _ = _ls(42, dedup=True)
mac("NDedupTrain", f"{len(Xd):,}")
mac("NDedupTest", f"{len(Xtd):,}")

# ---- human evaluation -----------------------------------------------------------------------
hs = ROOT / "human_eval" / "summary.csv"
sheet = pd.read_csv(ROOT / "human_eval" / "sheet.csv")
rated = pd.to_numeric(sheet.score, errors="coerce").notna().sum()
mac("HumanRated", str(int(rated)))
mac("HumanTotal", str(len(sheet)))
if hs.exists() and rated == len(sheet):
    h = pd.read_csv(hs).set_index("attack")
    for a, k in (("a1", "AOne"), ("a2", "ATwo"), ("a3", "AThree"), ("combined", "Comb")):
        mac(f"Human{k}", pct(h.loc[a, "share_2_or_3"], 0))
    mac("HumanDone", "1")
else:
    for k in ("AOne", "ATwo", "AThree", "Comb"):
        mac(f"Human{k}", "\\textbf{[pending]}")
    mac("HumanDone", "0")

# ---- one message under each attack (documentation.tex) --------------------------------------------
smp = pd.read_csv(R / "attack_samples_seed42.csv")
orig = "Mobile Club: Choose any of the top quality items for your mobile. 7cfca1a"
ex = smp[smp.original == orig].set_index("attack")
def tx(s):
    return s.replace("&", "\\&").replace("%", "\\%").replace("$", "\\$").replace("#", "\\#").replace("_", "\\_")
def sc(v):
    return f"{v:.2f}".replace("-", "$-$")
rows_ex = [["None", tx(orig), sc(ex.loc["a1", "nb_score_before"])]]
for a, lab in (("a1", "A1"), ("a2", "A2"), ("a3", "A3"), ("combined", "All")):
    rows_ex.append([lab, tx(ex.loc[a, "attacked"]), sc(ex.loc[a, "nb_score_after"])])
table("examples", ["Attack", "Message", "NB score"], rows_ex, "lp{6.2cm}r")

# ---- write -------------------------------------------------------------------------------------
(G / "numbers.tex").write_text("% GENERATED by scripts/paper_numbers.py from results/. Do not edit.\n"
                               + "".join(f"\\newcommand{{\\{k}}}{{{v}}}\n" for k, v in macros.items()))
for png in ("class_distribution", "cm_nb", "cm_lr", "cm_svm", "roc_pr", "before_after",
            "damage_vs_strength"):
    shutil.copy(R / f"{png}.png", F / f"{png}.png")
print(f"wrote {len(macros)} macros and {len(list(G.glob('tab_*.tex')))} tables to paper/generated/, "
      f"figures to paper/figures/")
