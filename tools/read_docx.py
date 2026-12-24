#!/usr/bin/env python3
"""Read a Word file back as Markdown source, or report how it is styled.

Usage: python tools/read_docx.py FILE.docx            Markdown, for comparing with the source
       python tools/read_docx.py FILE.docx --profile  fonts, colors, headings and tables, as JSON
       python tools/read_docx.py EDITED.docx --against BUILT.docx   what a person changed

Diagrams come back as [diagram]. Comments and tracked changes are counted, because a reviewer
left them for someone to answer: tracked insertions are included and deletions are left out.
"""
import argparse, collections, difflib, json, re, zipfile
from docx import Document
from docx.oxml.ns import qn
from docx.table import Table
from docx.text.paragraph import Paragraph

W = qn("w:t")


def text(par, plain=False):
    out = []
    for r in par._p.iter(qn("w:r")):
        t = "".join(x.text or "" for x in r.iter(W))
        if not t:
            continue
        pr = r.find(qn("w:rPr"))
        on = lambda tag: pr is not None and pr.find(qn(tag)) is not None and pr.find(qn(tag)).get(qn("w:val")) not in ("0", "false")
        mark = ""
        if not plain and t.strip():
            shaded = pr is not None and (pr.find(qn("w:shd")) is not None or pr.find(qn("w:highlight")) is not None)
            mark = "[[" if shaded and t.strip().startswith("[") else "**" if on("w:b") else "*" if on("w:i") else ""
        if out and out[-1][0] == mark:
            out[-1][1] += t
        else:
            out.append([mark, t])
    res = ""
    for m, t in out:
        core = t.strip()
        lead, tail = t[:len(t) - len(t.lstrip())], t[len(t.rstrip()):]
        res += lead + ("[" + core + "]" if m == "[[" else m + core + m) + tail if m else t
    return res.strip()


def level(par):
    m = re.match(r"heading (\d)", (par.style.name or "").lower())
    return int(m[1]) if m else 0


def blocks(doc):
    for e in doc.element.body:
        if e.tag == qn("w:p"):
            yield Paragraph(e, doc)
        elif e.tag == qn("w:tbl"):
            yield Table(e, doc)


def markdown(doc):
    out = []
    for b in blocks(doc):
        if isinstance(b, Table):
            rows = [[" ".join(filter(None, (text(p, ri == 0 or ci == 0) if not re.search(r"\[", p.text) else text(p) for p in c.paragraphs))).replace("|", "\\|")
                     for ci, c in enumerate(r.cells)] for ri, r in enumerate(b.rows)]
            out += ["| " + " | ".join(rows[0]) + " |", "|" + "---|" * len(rows[0])]
            out += ["| " + " | ".join(r) + " |" for r in rows[1:]] + [""]
            continue
        if b._p.find(".//" + qn("w:drawing")) is not None:
            out += ["[diagram]", ""]
        h, t = level(b), text(b, bool(level(b)))
        if t:
            bullet = "List" in (b.style.name or "") or b._p.find(".//" + qn("w:numPr")) is not None
            out += ["#" * (h + 1) + " " + t if h else "- " + t if bullet else t, ""]
    return re.sub(r"(\n- .*)\n(?=\n- )", r"\1", "\n".join(out)).strip() + "\n"


def profile(doc):
    styles = {(x.name or "").lower(): x.element for x in doc.styles}
    ids = {x.style_id: x.element for x in doc.styles}
    defaults = doc.styles.element.find(".//" + qn("w:rPrDefault"))

    def st(name):
        """Follow the style and the styles it is based on, then the document defaults."""
        e, chain = styles.get(name), []
        if e is None:
            return None
        while e is not None and e not in chain:
            chain.append(e)
            base = e.find(qn("w:basedOn"))
            e = ids.get(base.get(qn("w:val"))) if base is not None else None
        def find(tag, attr):
            for src in chain + ([defaults] if defaults is not None else []):
                x = src.find(".//" + qn("w:rPr") + "/" + qn(tag))
                if x is not None and x.get(qn(attr)):
                    return x.get(qn(attr))
        size = find("w:sz", "w:val")
        return {"font": find("w:rFonts", "w:ascii"), "size_pt": float(size) / 2 if size else None, "color": find("w:color", "w:val")}
    fonts, sizes, fills, heads = collections.Counter(), collections.Counter(), collections.Counter(), []
    words = tables = pictures = 0
    for b in blocks(doc):
        if isinstance(b, Table):
            tables += 1
            hdr = b.rows[0]._tr if len(b.rows) else None
            for s in (hdr.iter(qn("w:shd")) if hdr is not None else ()):
                fills[s.get(qn("w:fill"))] += 1
            heads.append({"table": [c.text for c in b.rows[0].cells][:8], "rows": len(b.rows)} if hdr is not None else {})
            continue
        words += len(b.text.split())
        pictures += b._p.find(".//" + qn("w:drawing")) is not None
        if level(b):
            heads.append({"level": level(b), "heading": b.text})
        for r in b.runs:
            if r.font.name:
                fonts[r.font.name] += len(r.text)
            if r.font.size:
                sizes[r.font.size.pt] += len(r.text)
    s = doc.sections[0]
    return {"page_in": [round(s.page_width.inches, 2), round(s.page_height.inches, 2)],
            "margins_in": {k: round(getattr(s, k + "_margin").inches, 2) for k in ("left", "right", "top", "bottom")},
            "styles": {n: st(n) for n in ("normal", "title", "heading 1", "heading 2")},
            "fonts_set_directly": fonts.most_common(4), "sizes_set_directly": sizes.most_common(5),
            "table_header_fills": fills.most_common(3), "words_outside_tables": words, "tables": tables, "pictures": pictures, "outline": heads}


def main():
    ap = argparse.ArgumentParser(description="Read a Word file as Markdown, or profile its styling.")
    ap.add_argument("file"); ap.add_argument("--profile", action="store_true")
    ap.add_argument("--against", help="another Word file to compare the text with")
    a = ap.parse_args()
    doc = Document(a.file)
    x = doc.element.body
    ins, dele = len(list(x.iter(qn("w:ins")))), len(list(x.iter(qn("w:del"))))
    with zipfile.ZipFile(a.file) as z:
        com = len(re.findall(rb"<w:comment ", z.read("word/comments.xml"))) if "word/comments.xml" in z.namelist() else 0
    if a.against:
        old, new = markdown(Document(a.against)).splitlines(), markdown(doc).splitlines()
        diff = [d for d in difflib.unified_diff(old, new, lineterm="", n=0) if not d.startswith(("---", "+++", "@@"))]
        print(f"{com} comments, {ins} tracked insertions, {dele} tracked deletions")
        print("\n".join(d for d in diff if d[1:].strip()) or "No text differences.")
    elif a.profile:
        print(json.dumps({**profile(doc), "comments": com, "tracked_changes": ins + dele}, indent=1, ensure_ascii=False))
    else:
        if com or ins or dele:
            print(f"<!-- {com} comments, {ins} tracked insertions, {dele} tracked deletions: read them in Word -->\n")
        print(markdown(doc), end="")


if __name__ == "__main__":
    main()
