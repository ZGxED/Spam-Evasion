#!/usr/bin/env bash
# Rebuild paper/Evasion-Proof-Spam-Detection-IEEE.docx from paper/main.tex (needs pandoc and python-docx).
#   bash paper/docx_tools/make_docx.sh
set -euo pipefail
cd "$(dirname "$0")/.."
W=$(mktemp -d); trap 'rm -rf "$W"' EXIT
cp -r generated figures "$W"/
python3 docx_tools/pre.py main.tex "$W/pre.tex"
(cd "$W" && pandoc pre.tex -o body.docx)
python docx_tools/post.py "$W/body.docx" Evasion-Proof-Spam-Detection-IEEE.docx
zip -qd Evasion-Proof-Spam-Detection-IEEE.docx '*/' 2>/dev/null || true
