"""Prepare paper/main.tex for pandoc: IEEE numbering of sections, tables, figures and citations."""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_text()
out = Path(sys.argv[2])
ROM = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII", "XIII", "XIV", "XV"]

body = src[src.index("\\begin{abstract}"):src.index("\\end{document}")]

# citations, numbered in order of the bibliography
keys = re.findall(r"\\bibitem\{([^}]+)\}", body)
num = {k: i + 1 for i, k in enumerate(keys)}
body = re.sub(r"~?\\cite\{([^}]+)\}", lambda m: " [" + "], [".join(str(num[k.strip()]) for k in m.group(1).split(",")) + "]", body)

# labels: sections (roman), tables (roman), figures (arabic)
labels, sec, tab, fig = {}, 0, 0, 0
for m in re.finditer(r"\\section\{|\\begin\{table\*?\}|\\begin\{figure\*?\}|\\label\{([^}]+)\}", body):
    t = m.group(0)
    if t.startswith("\\section"):
        sec += 1; cur = ROM[sec - 1]
    elif "table" in t:
        tab += 1; cur = ROM[tab - 1]
    elif "figure" in t:
        fig += 1; cur = str(fig)
    else:
        labels[m.group(1)] = cur
body = re.sub(r"\\ref\{([^}]+)\}", lambda m: labels[m.group(1)], body)
body = re.sub(r"\\label\{[^}]+\}", "", body)

# captions with IEEE prefixes; wide floats get markers for one-column sections
counter = {"table": 0, "figure": 0}
def float_env(m):
    kind, star, inner = m.group(1), m.group(2), m.group(3)
    counter[kind] += 1
    n = counter[kind]
    pre = f"TABLE {ROM[n - 1]}. " if kind == "table" else f"Fig. {n}. "
    inner = inner.replace("\\caption{", "\\caption{" + pre, 1)
    inner = re.sub(r"\\resizebox\{[^}]*\}\{!\}\{(\\input\{[^}]+\})\}", r"\1", inner)
    inner = inner.replace("\\centering", "")
    env = f"\\begin{{{kind}}}{inner}\\end{{{kind}}}"
    if star:
        env = f"\n\nWIDESTART\n\n{env}\n\nWIDEEND\n\n"
    return env
body = re.sub(r"\\begin\{(table|figure)(\*?)\}(?:\[[^]]*\])?(.*?)\\end\{\1\*?\}", float_env, body, flags=re.S)
body = re.sub(r"\\includegraphics(\[[^]]*\])?\{([a-z_]+)\}", r"\\includegraphics\1{figures/\2.png}", body)

# abstract and index terms as IEEE run-in paragraphs
body = re.sub(r"\\begin\{abstract\}\s*(.*?)\\end\{abstract\}", r"ABSTRACTSTART \1", body, flags=re.S)
body = re.sub(r"\\begin\{IEEEkeywords\}\s*(.*?)\\end\{IEEEkeywords\}", r"KEYWORDSSTART \1", body, flags=re.S)

# references as a numbered list of plain paragraphs
def bib(m):
    items = re.findall(r"\\bibitem\{([^}]+)\}(.*?)(?=\\bibitem|$)", m.group(1), flags=re.S)
    return "\\section*{References}\n\n" + "\n\n".join(f"[{num[k]}] {t.strip()}" for k, t in items)
body = re.sub(r"\\begin\{thebibliography\}\{\d+\}(.*?)\\end\{thebibliography\}", bib, body, flags=re.S)

preamble = src[:src.index("\\begin{document}")]
preamble = re.sub(r"\\documentclass(\[[^]]*\])?\{IEEEtran\}", r"\\documentclass{article}", preamble)
out.write_text(preamble + "\\begin{document}\n" + body + "\\end{document}\n")
print("citations", len(keys), "sections", sec, "tables", tab, "figures", fig)
