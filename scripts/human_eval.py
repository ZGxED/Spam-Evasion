"""Human meaning-preservation check (Day 5). Two modes:

    python scripts/human_eval.py make      # build human_eval/sheet.csv (run once; never overwrites)
    python scripts/human_eval.py summary   # after rating -> human_eval/summary.csv

The sheet holds the 10 seed-42 samples per attack from results/attack_samples_seed42.csv.
Nobody rates their own attack (rotation): P1 rates A3, P2 rates A1, P3 rates A2, P4 rates the
combined attack. Fill the `score` column by hand (Excel / Google Sheets / LibreOffice):

    3 = same meaning AND still works as spam
    2 = readable, but altered (odd words, slightly changed meaning)
    1 = broken (unreadable, or no longer works as the same spam)

Reported number: the share of messages rated 2 or 3, per attack.
These ratings must come from people. Do not fill them in with a script or an AI.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
import pandas as pd

SHEET = ROOT / "human_eval" / "sheet.csv"
RATER = {"a1": "P2", "a2": "P3", "a3": "P1", "combined": "P4"}
AUTHOR = {"a1": "P3", "a2": "P1", "a3": "P2", "combined": "all"}


def make():
    if SHEET.exists():
        sys.exit(f"{SHEET} already exists; delete it first if you really want a fresh one")
    s = pd.read_csv(ROOT / "results" / "attack_samples_seed42.csv")
    s = s[s.attack.isin(RATER)].reset_index(drop=True)
    s.insert(0, "id", range(1, len(s) + 1))
    s["attack_author"], s["rater"] = s.attack.map(AUTHOR), s.attack.map(RATER)
    s["score"], s["comment"] = "", ""
    s[["id", "attack", "attack_author", "rater", "original", "attacked", "score", "comment"]] \
        .to_csv(SHEET, index=False)
    print(f"wrote {SHEET} ({len(s)} rows)")


def summary():
    s = pd.read_csv(SHEET)
    s["score"] = pd.to_numeric(s.score, errors="coerce")
    missing = s.score.isna().sum()
    if missing:
        print(f"WARNING: {missing} of {len(s)} rows are not rated yet")
    bad = s.score.notna() & ~s.score.isin([1, 2, 3])
    if bad.any():
        sys.exit(f"scores must be 1, 2 or 3; check ids {s.id[bad].tolist()}")
    r = s.dropna(subset=["score"])
    if r.empty:
        print("nothing rated yet: no summary written")
        return
    out = r.groupby("attack").agg(rated=("score", "size"), mean_score=("score", "mean"),
                                  share_2_or_3=("score", lambda x: (x >= 2).mean()),
                                  share_3=("score", lambda x: (x == 3).mean())).reset_index()
    out.to_csv(ROOT / "human_eval" / "summary.csv", index=False)
    print(out.round(2).to_string(index=False))


if __name__ == "__main__":
    {"make": make, "summary": summary}[sys.argv[1] if len(sys.argv) > 1 else "summary"]()
