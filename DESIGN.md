---
name: Evasion-Proof Spam Detection
description: Live demo that replays a message against a model's decision line, attacked and defended.
colors:
  paper: "#F3F5F0"
  card: "#FFFFFF"
  ink: "#0B1F3A"
  soft: "#3D4C63"
  rule: "#D3D9CF"
  decision-line: "#F2C200"
  spam: "#E4572E"
  spam-deep: "#B23A17"
  spam-tint: "#FBEAE4"
  ham: "#1D6FD1"
  ham-tint: "#E6EEF9"
  neutral-bar: "#8A93A3"
typography:
  banner:
    fontFamily: "Barlow Condensed, Arial, sans-serif"
    fontSize: "28px"
    fontWeight: 800
    lineHeight: 1.1
    letterSpacing: "0.04em"
  heading:
    fontFamily: "Barlow Condensed, Arial, sans-serif"
    fontSize: "22px"
    fontWeight: 800
    lineHeight: 1.1
  body:
    fontFamily: "Barlow, Arial, sans-serif"
    fontSize: "16px"
    fontWeight: 400
    lineHeight: 1.45
  label:
    fontFamily: "Barlow, Arial, sans-serif"
    fontSize: "15px"
    fontWeight: 600
    lineHeight: 1.3
rounded:
  sm: "6px"
  md: "10px"
  lg: "12px"
  pill: "999px"
spacing:
  xs: "6px"
  sm: "10px"
  md: "18px"
  lg: "22px"
components:
  title-bar:
    backgroundColor: "{colors.ink}"
    textColor: "{colors.paper}"
    rounded: "{rounded.md}"
    padding: "14px 22px"
  replay-frame:
    backgroundColor: "{colors.card}"
    textColor: "{colors.ink}"
    rounded: "{rounded.lg}"
    padding: "14px 16px 16px"
  banner-spam:
    backgroundColor: "{colors.spam}"
    textColor: "#FFFFFF"
    typography: "{typography.banner}"
    rounded: "{rounded.sm}"
  banner-ham:
    backgroundColor: "{colors.ham}"
    textColor: "#FFFFFF"
    typography: "{typography.banner}"
    rounded: "{rounded.sm}"
  pill:
    backgroundColor: "{colors.card}"
    textColor: "{colors.ink}"
    rounded: "{rounded.pill}"
    padding: "5px 14px"
  pill-selected:
    backgroundColor: "{colors.ink}"
    textColor: "#FFFFFF"
    rounded: "{rounded.pill}"
---

## Overview
A broadcast decision replay. Every message is replayed in three frames (original, attacked,
defended) against a drawn yellow decision line, and the verdict flips on that line. Light pitch-paper
ground for a projected classroom; navy shell bar; condensed caps for banners and frame titles only.
Everything shown is computed live; explanations are one plain sentence.

## Colors
Ink navy carries the shell and selected controls. The yellow decision line is reserved for the
threshold (and focus rings). Orange means spam, blue means ham or normal chat, everywhere: verdict
banners, word-push bars, track halves, results bars. Grey is the clean baseline only. A verdict is
always spelled out in words; colour never carries it alone.

## Typography
Barlow Condensed 800 in caps for the title bar, frame titles and verdict banners. Barlow for
everything else. Four sizes: 28 (banner and title), 22 (frame title), 16–17 (text), 13–15
(labels, legends). Rank by weight, not new sizes. Numbers use tabular figures.

## Layout
Replay tab: a narrow control column (message, model, attack pills, defense pills) and a wide
stage: the message with changes marked, then three equal frames side by side, then a definition
list explaining score, model, attack and defense. Frames stack to one column under 900px. The grid
never moves between states; only the marker, banner and bars change. Results tab: one recall chart,
plain findings with honest limits, then expanders with every table and figure.

## Elevation & Depth
Flat paper with one soft shadow on replay frames (0 2px 10px ink at 6%) and on the score marker.

## Shapes
Pills for choices, 10–12px rounded frames, 6px banners. Changed words get a solid orange circle,
added words a dashed blue circle, drawn in place.

## Components
- **Replay frame:** title and score, score track (blue half, orange half, yellow line at 0, ink
  marker), verdict banner, one-sentence why, six biggest word pushes as diverging bars, ignored
  words.
- **Empty frame:** dashed border with a one-sentence instruction, same size as a frame.
- **Pills:** Streamlit radios restyled; the selected pill is ink with white text.

## Do's and Don'ts
- Do keep every number live or read from `results/`.
- Do move only the marker, banner and bars between states; one 0.4 s motion with a slight overshoot.
- Don't add eyebrows or tracked-caps labels above headings.
- Don't use the decision-line yellow for anything but the threshold and focus.
- Don't let colour be the only signal of a verdict.
