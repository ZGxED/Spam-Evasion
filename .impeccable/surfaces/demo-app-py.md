---
version: 1
slug: "demo-app-py"
primary_target: "demo/app.py"
related_targets: []
---

# Surface brief: demo/app.py (Streamlit demo)

Mode: Operate. Audience: projected during the 5-minute talk (P3 drives, about 60 s) and opened alone by the professor on Streamlit Cloud. Job: understand how a model scores a message against its threshold, how each attack pushes the score across, and how each defense pulls it back; then see the headline results. Constraints: Streamlit only; custom visuals in HTML/CSS/SVG via st.html/markdown; tests/test_app.py expects metric[0] "SPAM…" for example 1 and metric[1] "HAM…" after the combined attack; every number real.

## Direction contract

THESIS: Every message is replayed frame by frame against a drawn decision line; the decision flips on that line. Refuses the default Streamlit sidebar-plus-metric-tiles dashboard.

OWN-WORLD: Broadcast replay graphics on a light pitch-paper ground #F3F5F0; ink navy #0B1F3A shell bar; a yellow #F2C200 decision line outlined in ink; spam orange #E4572E, ham blue #1D6FD1 banners always spelled out in words. Barlow Condensed 800 caps for banners and headings, Barlow for text. Four type sizes. Changed words circled in place.

STORY: Pick a message, model, attack, defense. The replay shows three frames: original, attacked, defended; each frame a score track with the marker sliding to its score and a SPAM/HAM banner. One plain sentence per frame says why. A "How it works" row explains the model, the attack and the defense in one line each. Results tab: four headline numbers, then expandable full tables.

FIRST VIEWPORT: Navy title bar. Left column: message picker and text box, model select, attack and defense segmented choices. Main: the message with changed words circled, then three equal replay frames side by side (track, yellow line at the centre, marker, banner, one-line why). Primary action: the attack choice; the replay updates on change.

FORM: Decision Replay, my grounded list position 7, seed: 3df25c969c0ab53b. Raises: fixed grid, only marker and verdict change (split-flap); one 0.4 s ease-out overshoot timing (zoo map); in-place circled changes (event catalog); repeated track as small multiples (bitmap specimen); four type sizes, rank by weight and case (timetable rack).

FINISH: unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance
