# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users
- **The audience of our 5-minute course talk.** The app is projected while P3 demonstrates it for about 60 seconds, so it must read from the back of a room and need few clicks.
- **The professor, afterwards and alone.** They open the deployed app on Streamlit Community Cloud with none of us there. The app must explain itself.

## Product Purpose
This is a teaching demo for a university project, "Evasion-Proof Spam Detection", which extends Project 21 (SMS spam detection) of the AI course compendium. The app shows, on a real message:
- how a classical spam model turns text into a spam score and compares it with a decision threshold;
- how each of three readable attacks pushes that score below the threshold;
- how each defense pushes it back.

It also gives the headline experimental results. Success: a viewer who has never seen the project understands the full story (models, attacks, defenses, results) in one or two minutes.

## Positioning
Every number and verdict in the app is real. It comes from the project's own trained models and the `results/` files the paper uses. The explanations are simplified, but the behaviour is never faked.

## Operating Context
- The app is projected on a classroom screen during the talk, with P3 driving and the speaker notes for slide 9 as the script.
- It is opened later on Streamlit Community Cloud (branch `finish-all` or `main`, file `demo/app.py`, Python 3.12).
- It belongs with the paper (`paper/`), the notebook (`notebooks/`) and the slide deck.

## Capabilities and Constraints
- Stack: Streamlit (`demo/app.py`), pinned in `requirements.txt`. Custom visuals must be HTML, CSS or SVG rendered inside Streamlit.
- Models: Multinomial Naive Bayes, Logistic Regression and a linear SVM, trained on the seed-42 split and cached.
- Spam score: `spam_score` gives a log-odds or decision value, and the threshold is 0 (score > 0 means spam).
- Attacks: A1 obfuscation, A2 good-word insertion, A3 synonym swap, and Combined. Strengths are frozen in `src/config.py`.
- Defenses: none, D1 normalization, D2 adversarial training, D1 + D2.
- A3 queries the model about 188 times per message, so it runs in about a second.
- The deployed app downloads WordNet on its first start.
- `tests/test_app.py` drives the app with AppTest and reads `st.session_state["verdicts"]`: for the first example and the default defense (Both) it expects SPAM, then HAM after the combined attack, then SPAM again for the defended frame.

## Brand Commitments
None beyond the project name, "Evasion-Proof Spam Detection". The slide deck uses Space Grotesk and Inter on ink #14213D and paper #F6F5F0, with blue #1D6FD1 for defended and orange #F47230 for attacked. The app may follow it for consistency, but this is not a binding commitment.

## Evidence on Hand
- 5-seed results in `results/summary_ci.csv`, `mcnemar_summary.csv`, `loao_seed42.csv` and `a1_tricks_seed42.csv`.
- Figures in `results/*.png`.
- Real attacked samples in `results/attack_samples_seed42.csv`.
- No human-evaluation numbers yet (`human_eval/summary.csv` is written only after the team rates the sheet). Do not invent them.

## Product Principles
1. Show the mechanism, not just the verdict: score, threshold and what moved it.
2. Every claim is real and traceable to `results/` or a live model.
3. Plain language first, technical names second.
4. Readable on a projector and by someone alone.
5. Be honest about the limits: the defenses do not transfer to unseen attacks, and NB pays a clean cost.

## Accessibility & Inclusion
The app must be readable when projected: large type, strong contrast. Colour never carries meaning alone: the verdicts are also written as words.
