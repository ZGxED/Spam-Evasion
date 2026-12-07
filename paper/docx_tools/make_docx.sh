#!/usr/bin/env bash
# Rebuild the Word versions (needs pandoc and python-docx):
#   paper/Evasion-Proof-Spam-Detection-IEEE.docx            short IEEE paper   (from main.tex)
#   paper/Evasion-Proof-Spam-Detection-Documentation.docx   full documentation (from documentation.tex):
#                                                           cover page, contents, IEEE two-column body
#   bash paper/docx_tools/make_docx.sh
set -euo pipefail
cd "$(dirname "$0")/.."
W=$(mktemp -d); trap 'rm -rf "$W"' EXIT
cp -r generated figures "$W"/
build() {  # $1 source .tex, $2 output .docx, $3 mode (paper|doc)
  python3 docx_tools/pre.py "$1" "$W/pre.tex"
  (cd "$W" && pandoc pre.tex -o body.docx)
  python docx_tools/post.py "$W/body.docx" "$2" "$3"
  zip -qd "$2" '*/' 2>/dev/null || true
}
build main.tex Evasion-Proof-Spam-Detection-IEEE.docx paper
build documentation.tex Evasion-Proof-Spam-Detection-Documentation.docx doc
