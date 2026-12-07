"""Turn pandoc's body.docx into an IEEE-conference-style Word document."""
import copy
import sys

import docx
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt

IN, OUT = sys.argv[1], sys.argv[2]
DOC = len(sys.argv) > 3 and sys.argv[3] == "doc"   # full documentation: cover page + contents
ROM = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII", "XIII", "XIV", "XV", "XVI"]
FONT = "Times New Roman"
TITLE = "Evasion-Proof Spam Detection? Readable Attacks and Cheap Defenses on Classical SMS Spam Filters"
AUTHORS = [("Abdullah Zain", "241012613"), ("Mohammed Saeed", "241005449"), ("Yahya Kahilo", "241014458"),
           ("Omar Hamdy", "241004706"), ("Kareem Atif", "241004906")]
AFFIL = ["Arab Academy for Science, Technology and Maritime Transport (AASTMT)",
         "Supervised by Prof. Mohamed Elhamahmy"]
UNNUMBERED = {"References", "Author Contributions", "Team and Contributions", "Appendix: How to Reproduce"}
ROLES = {"Abdullah Zain": "Linear SVM, obfuscation attack (A1), demo application",
         "Mohammed Saeed": "Project lead, evaluation and statistics, documentation",
         "Yahya Kahilo": "Logistic Regression, synonym attack (A3)",
         "Omar Hamdy": "Multinomial Naive Bayes, good-word attack (A2)",
         "Kareem Atif": "Defenses: normalization (D1), adversarial training (D2)"}
DATE = "December 2026"
COL_W, PAGE_W = Inches(3.45), Inches(7.0)

d = docx.Document(IN)
COVER_TBL = None


def font(rpr_owner, size=None, bold=None, italic=None, small_caps=None):
    f = rpr_owner.font
    f.name = FONT
    rpr = rpr_owner.element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rfonts.set(qn(a), FONT)
    if size: f.size = Pt(size)
    if bold is not None: f.bold = bold
    if italic is not None: f.italic = italic
    if small_caps is not None: f.small_caps = small_caps


# ---- styles --------------------------------------------------------------------------------
st = d.styles
BYNAME = {x.name: x for x in st}
class _S(dict):
    def __getitem__(self, k): return BYNAME[k]
st = _S()
for name in ["Normal", "Body Text", "First Paragraph", "Compact"]:
    if name in BYNAME:
        s = st[name]; font(s, 10)
        pf = s.paragraph_format
        pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        pf.first_line_indent = Inches(0.14)
        pf.space_before, pf.space_after, pf.line_spacing = Pt(0), Pt(0), 1.0
h1 = st["Heading 1"]; font(h1, 10, bold=False, italic=False, small_caps=True)
h1.font.color.rgb = None
h1.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
h1.paragraph_format.space_before, h1.paragraph_format.space_after = Pt(8), Pt(4)
h1.paragraph_format.keep_with_next = True
h2 = st["Heading 2"]; font(h2, 10, bold=False, italic=True)
h2.font.color.rgb = None
h2.paragraph_format.space_before, h2.paragraph_format.space_after = Pt(4), Pt(2)
h2.paragraph_format.keep_with_next = True
for name, align in [("Table Caption", WD_ALIGN_PARAGRAPH.CENTER), ("Image Caption", WD_ALIGN_PARAGRAPH.JUSTIFY)]:
    s = st[name]; font(s, 8, italic=False)
    s.paragraph_format.alignment = align
    s.paragraph_format.first_line_indent = Inches(0)
    s.paragraph_format.space_before, s.paragraph_format.space_after = Pt(4), Pt(6)
cf = st["Captioned Figure"]; cf.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
cf.paragraph_format.first_line_indent = Inches(0)
for name in ["Verbatim Char"]:
    if name in BYNAME:
        st[name].font.name = "Courier New"; st[name].font.size = Pt(9)
for name in ["Hyperlink"]:
    if name in BYNAME:
        st[name].font.color.rgb = None; st[name].font.underline = False

# ---- page and sections ---------------------------------------------------------------------
body = d.element.body
final = body.find(qn("w:sectPr"))
for el in list(final):
    if el.tag in (qn("w:pgSz"), qn("w:pgMar"), qn("w:cols"), qn("w:type")):
        final.remove(el)
pgSz = OxmlElement("w:pgSz"); pgSz.set(qn("w:w"), "12240"); pgSz.set(qn("w:h"), "15840")
pgMar = OxmlElement("w:pgMar")
for k, v in dict(top=1080, bottom=1440, left=900, right=900, header=720, footer=720, gutter=0).items():
    pgMar.set(qn(f"w:{k}"), str(v))
final.insert(0, pgMar); final.insert(0, pgSz)


def sect(cols, continuous=True):
    s = copy.deepcopy(final)
    for el in s.findall(qn("w:cols")) + s.findall(qn("w:type")):
        s.remove(el)
    if continuous:
        t = OxmlElement("w:type"); t.set(qn("w:val"), "continuous"); s.insert(0, t)
    c = OxmlElement("w:cols"); c.set(qn("w:num"), str(cols)); c.set(qn("w:space"), "360")
    s.append(c)
    return s


c = OxmlElement("w:cols"); c.set(qn("w:num"), "2"); c.set(qn("w:space"), "360"); final.append(c)
t = OxmlElement("w:type"); t.set(qn("w:val"), "continuous"); final.insert(0, t)


def end_section_here(p, cols, continuous=True):
    ppr = p._p.get_or_add_pPr()
    ppr.append(sect(cols, continuous))


# ---- title and authors (one-column section at the top) ---------------------------------------
first = d.paragraphs[0]
def before(text_runs, size, align=WD_ALIGN_PARAGRAPH.CENTER, after=0, italic=False):
    p = first.insert_paragraph_before()
    p.style = st["Normal"]
    p.paragraph_format.alignment = align
    p.paragraph_format.first_line_indent = Inches(0)
    p.paragraph_format.space_after = Pt(after)
    for txt in text_runs:
        r = p.add_run(txt); font(r, size, italic=italic)
    return p
def page_break(p):
    r = p.add_run(); br = OxmlElement("w:br"); br.set(qn("w:type"), "page"); r._r.append(br)


if not DOC:
    before([TITLE], 24, after=14)
    before(["   ·   ".join(f"{n} ({i})" for n, i in AUTHORS[:3])], 11, after=0)
    before(["   ·   ".join(f"{n} ({i})" for n, i in AUTHORS[3:])], 11, after=4)
    for k, a in enumerate(AFFIL):
        last = before([a], 10, after=14 if k == len(AFFIL) - 1 else 0, italic=True)
    end_section_here(last, 1, continuous=False)
else:
    # page 1: cover
    p = before([AFFIL[0]], 15, after=6); p.runs[0].bold = True
    before(["Course Project · Technical Documentation (IEEE format)"], 12, after=120)
    p = before(["Evasion-Proof Spam Detection?"], 30, after=8); p.runs[0].bold = True
    before(["Readable Attacks and Cheap Defenses on Classical SMS Spam Filters"], 16, after=96, italic=True)
    p = before(["Prepared by"], 13, after=8); p.runs[0].bold = True
    tbl = d.add_table(rows=1 + len(AUTHORS), cols=3)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    for j, h in enumerate(["Name", "Student ID", "Role"]):
        cell = tbl.rows[0].cells[j]; cell.text = h
    for i, (n, sid) in enumerate(AUTHORS, start=1):
        for j, v in enumerate([n, sid, ROLES[n]]):
            tbl.rows[i].cells[j].text = v
    for i, row in enumerate(tbl.rows):
        for j, (cell, w) in enumerate(zip(row.cells, (Inches(1.7), Inches(1.2), Inches(3.6)))):
            cell.width = w
            for cp in cell.paragraphs:
                cp.paragraph_format.first_line_indent = Inches(0)
                cp.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT if j != 1 else WD_ALIGN_PARAGRAPH.CENTER
                cp.paragraph_format.space_before = cp.paragraph_format.space_after = Pt(3)
                for r in cp.runs: font(r, 11, bold=(i == 0))
    first._p.addprevious(tbl._tbl)
    COVER_TBL = tbl._tbl
    p = before(["Supervised by"], 13, after=4); p.paragraph_format.space_before = Pt(60); p.runs[0].bold = True
    before(["Prof. Mohamed Elhamahmy"], 14, after=72)
    p = before([DATE], 12, after=0)
    page_break(p)
    # page 2: table of contents
    p = before(["Table of Contents"], 16, after=12); p.runs[0].bold = True
    p = before([], 10, align=WD_ALIGN_PARAGRAPH.LEFT)
    for kind, val in (("begin", None), ("instr", 'TOC \\o "1-2" \\h \\z \\u'), ("separate", None),
                      ("text", "Right-click here and choose Update Field to build the table of contents."),
                      ("end", None)):
        r = p.add_run()
        if kind == "instr":
            it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = val; r._r.append(it)
        elif kind == "text":
            r.text = val
        else:
            fc = OxmlElement("w:fldChar"); fc.set(qn("w:fldCharType"), kind); r._r.append(fc)
    end_section_here(p, 1, continuous=False)
    # Word asks to update fields (the contents) when the file is opened
    sett = d.settings.element
    uf = OxmlElement("w:updateFields"); uf.set(qn("w:val"), "true")
    later = [qn(f"w:{t}") for t in ("hdrShapeDefaults", "footnotePr", "endnotePr", "compat", "docVars", "rsids",
                                     "mathPr", "attachedSchema", "themeFontLang", "clrSchemeMapping",
                                     "doNotIncludeSubdocsInStats", "doNotAutoCompressPictures", "forceUpgrade",
                                     "captions", "readModeInkLockDown", "smartTagType", "schemaLibrary",
                                     "shapeDefaults", "doNotEmbedSmartTags", "decimalSymbol", "listSeparator")]
    nxt = next((e for e in sett if e.tag in later), None)
    nxt.addprevious(uf) if nxt is not None else sett.append(uf)
FIRST_BODY_BREAK = DOC   # the first body section starts on a new page (page 3)

# ---- body paragraphs -----------------------------------------------------------------------
n1 = n2 = 0
wide = False
for p in d.paragraphs:
    txt = p.text
    if p.style.name == "Heading 1":
        title = txt.strip()
        if title in UNNUMBERED:
            label = title
        else:
            n1 += 1; n2 = 0; label = f"{ROM[n1 - 1]}. {title}"
        for r in p.runs[1:]:
            r._r.getparent().remove(r._r)
        if p.runs:
            p.runs[0].text = label
        for r in p.runs: font(r, 10, bold=False, small_caps=True)
    elif p.style.name == "Heading 2":
        n2 += 1
        if p.runs:
            p.runs[0].text = f"{chr(64 + n2)}. " + p.runs[0].text
            for r in p.runs[1:]:
                pass
        for r in p.runs: font(r, 10, bold=False, italic=True)
    elif txt.startswith("ABSTRACTSTART") or txt.startswith("KEYWORDSSTART"):
        abstract = txt.startswith("ABSTRACT")
        r0 = p.runs[0]
        r0.text = r0.text.replace("ABSTRACTSTART ", "").replace("KEYWORDSSTART ", "")
        for r in p.runs: font(r, 9, bold=True)
        lead = p.runs[0]._r
        new = copy.deepcopy(lead)
        lead.addprevious(new)
        from docx.text.run import Run
        nr = Run(new, p)
        nr.text = "Abstract—" if abstract else "Index Terms—"
        font(nr, 9, bold=True, italic=True)
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.first_line_indent = Inches(0.14)
    elif txt.strip() in ("WIDESTART", "WIDEEND"):
        start = txt.strip() == "WIDESTART"
        for r in p.runs: r.text = ""
        p.paragraph_format.space_after = Pt(0)
        # a section break paragraph ends the section before it
        end_section_here(p, 2 if start else 1, continuous=not FIRST_BODY_BREAK)
        FIRST_BODY_BREAK = False
        wide = start
    elif txt.startswith("[") and txt[1:3].rstrip("]").isdigit():
        p.paragraph_format.first_line_indent = Inches(0)
        for r in p.runs: font(r, 8)
    # images: fit the column (or the page for wide figures)
    for blip in p._p.iter(qn("wp:extent")):
        cx, cy = int(blip.get("cx")), int(blip.get("cy"))
        limit = PAGE_W if wide else COL_W
        if cx > limit or (not wide and cx < limit * 0.8):
            ratio = limit / cx
            blip.set("cx", str(int(cx * ratio))); blip.set("cy", str(int(cy * ratio)))
            for ext in p._p.iter(qn("a:ext")):
                ext.set("cx", str(int(cx * ratio))); ext.set("cy", str(int(cy * ratio)))

# ---- tables: small type, booktabs rules, centred ------------------------------------------------
def border(parent, tag, val="single", sz=6):
    e = OxmlElement(f"w:{tag}"); e.set(qn("w:val"), val); e.set(qn("w:sz"), str(sz)); e.set(qn("w:color"), "000000")
    parent.append(e)

for tb in d.tables:
    if tb._tbl is COVER_TBL:
        continue
    if any(True for _ in tb._tbl.iter(qn("w:drawing"))):   # side-by-side figures: no rules, fit the page
        tb.alignment = WD_TABLE_ALIGNMENT.CENTER
        exts = list(tb._tbl.iter(qn("wp:extent")))
        total = sum(int(e.get("cx")) for e in exts)
        if total > PAGE_W:
            ratio = PAGE_W / total
            for e in exts:
                e.set("cx", str(int(int(e.get("cx")) * ratio))); e.set("cy", str(int(int(e.get("cy")) * ratio)))
            for e in tb._tbl.iter(qn("a:ext")):
                e.set("cx", str(int(int(e.get("cx")) * ratio))); e.set("cy", str(int(int(e.get("cy")) * ratio)))
        continue
    tb.alignment = WD_TABLE_ALIGNMENT.CENTER
    tblPr = tb._tbl.tblPr
    for old in tblPr.findall(qn("w:tblBorders")):
        tblPr.remove(old)
    b = OxmlElement("w:tblBorders")
    for tag in ("top", "left", "bottom", "right", "insideH", "insideV"):
        border(b, tag, sz=8) if tag in ("top", "bottom") else border(b, tag, val="nil", sz=0)
    after = [qn(f"w:{t}") for t in ("shd", "tblLayout", "tblCellMar", "tblLook", "tblCaption", "tblDescription")]
    nxt = next((e for e in tblPr if e.tag in after), None)
    nxt.addprevious(b) if nxt is not None else tblPr.append(b)
    for i, row in enumerate(tb.rows):
        for cell in row.cells:
            for p in cell.paragraphs:
                p.paragraph_format.first_line_indent = Inches(0)
                p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
                for r in p.runs: font(r, 8)
            if i == 0:
                tcPr = cell._tc.get_or_add_tcPr()
                tb_ = OxmlElement("w:tcBorders"); border(tb_, "bottom", sz=4)
                later = [qn(f"w:{t}") for t in ("shd", "noWrap", "tcMar", "textDirection", "tcFitText", "vAlign", "hideMark")]
                nxt = next((e for e in tcPr if e.tag in later), None)
                nxt.addprevious(tb_) if nxt is not None else tcPr.append(tb_)

# page numbers in the footer (none on the cover)
sec0 = d.sections[0]
if DOC:
    sec0.different_first_page_header_footer = True
fp = sec0.footer.paragraphs[0]
fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
for kind in ("begin", "instr", "separate", "text", "end"):
    r = fp.add_run()
    if kind == "instr":
        it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = "PAGE"; r._r.append(it)
    elif kind == "text":
        r.text = "1"
    else:
        fc = OxmlElement("w:fldChar"); fc.set(qn("w:fldCharType"), kind); r._r.append(fc)
    font(r, 9)

# pandoc writes short list ids; the schema wants 8 hex digits
try:
    for e in d.part.numbering_part.element.iter(qn("w:nsid")):
        e.set(qn("w:val"), e.get(qn("w:val"))[-8:].rjust(8, "0"))
except NotImplementedError:
    pass

# core properties
d.core_properties.title = TITLE
d.core_properties.author = ", ".join(n for n, _ in AUTHORS)
d.core_properties.subject = "AASTMT · supervised by Prof. Mohamed Elhamahmy"
d.save(OUT)
print("saved", OUT, "sections:", n1, "tables:", len(d.tables))
