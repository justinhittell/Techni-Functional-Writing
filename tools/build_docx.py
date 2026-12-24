#!/usr/bin/env python3
"""Turn a document written in Markdown into a styled Word file.

Usage: python tools/build_docx.py SOURCE.md OUTPUT.docx [--style house-style/style.json] [--force]

Source format
  ---                      front matter: `kind` and `title`, then any other
  kind: Functional document   `Label: value` lines, shown in the table under the title
  ---
  ## Heading / ### Subheading, paragraphs, `- ` bullets, pipe tables
  **bold**, *italic*, [[text the user must fill in]]
  <!-- table: widths=9,50,41 plain tall split size=9 -->   optional, before a table
      widths  relative column widths     plain  first column not bold
      (leave every header cell empty for a table with no header row)
      tall    signature-height rows      split  allow the table to cross pages
  <!-- pagebreak -->
  ```flow                  a row of steps; `group: Name` boxes the lines marked with *
  Title | short text
  ```
"""
import argparse, io, json, re, sys
from pathlib import Path

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT as VA, WD_ROW_HEIGHT_RULE
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

ROOT = Path(__file__).resolve().parent.parent
INLINE = re.compile(r"(\*\*.+?\*\*|\[\[.+?\]\]|(?<!\*)\*[^*\s][^*]*\*(?!\*))")
KEEP_TOGETHER_ROWS = 14


def parse(text):
    m = re.match(r"\s*---\n(.*?)\n---\n(.*)", text, re.S)
    if not m:
        raise SystemExit("The source needs front matter with `kind` and `title`.")
    meta = [tuple(s.strip() for s in ln.split(":", 1)) for ln in m[1].splitlines() if ":" in ln]
    keys = {k.lower(): v.replace("[[", "[").replace("]]", "]") if k.lower() in ("kind", "title") else v for k, v in meta}
    for need in ("kind", "title"):
        if not keys.get(need):
            raise SystemExit(f"Front matter is missing `{need}`.")
    blocks, opts, lines, i = [], {}, m[2].splitlines(), 0
    while i < len(lines):
        ln = lines[i].rstrip()
        if not ln.strip():
            i += 1
        elif ln.startswith("```flow"):
            body = []
            i += 1
            while i < len(lines) and not lines[i].startswith("```"):
                body.append(lines[i]); i += 1
            i += 1
            blocks.append(("flow", [b for b in body if b.strip()]))
        elif c := re.match(r"<!--\s*(.*?)\s*-->$", ln):
            if c[1] == "pagebreak":
                blocks.append(("break", None))
            elif c[1].startswith("table:"):
                opts = {k: v or True for k, _, v in (w.partition("=") for w in c[1][6:].split())}
            i += 1
        elif h := re.match(r"(#{2,3}) (.+)", ln):
            blocks.append((f"h{len(h[1]) - 1}", h[2])); i += 1
        elif ln.startswith("# "):
            raise SystemExit("Use `title` in the front matter instead of a # heading.")
        elif ln.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                rows.append([c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", lines[i].strip())[1:-1]]); i += 1
            if len(rows) < 2 or not all(re.fullmatch(r":?-+:?", c) for c in rows[1]):
                raise SystemExit(f"Table needs a header and a --- row: {rows[0]}")
            bad = [r for r in rows if len(r) != len(rows[0])]
            if bad:
                raise SystemExit(f"Table row has the wrong number of cells: {bad[0]}")
            blocks.append(("table", (rows[0] if any(rows[0]) else None, rows[2:], opts))); opts = {}
        elif ln.startswith("- "):
            blocks.append(("bullet", ln[2:])); i += 1
        else:
            para = []
            while i < len(lines) and lines[i].strip() and not re.match(r"(#|\||- |<!--|```)", lines[i]):
                para.append(lines[i].strip()); i += 1
            if not para:
                raise SystemExit(f"Cannot read this line: {ln}")
            blocks.append(("p", " ".join(para)))
    return meta, keys, blocks


def el(tag, **attrs):
    e = OxmlElement(tag)
    for k, v in attrs.items():
        e.set(qn("w:" + k), str(v))
    return e


class Builder:
    def __init__(self, st):
        self.st, self.doc = st, Document()
        s = self.doc.sections[0]
        s.page_width, s.page_height = Inches(st["page_width_in"]), Inches(st["page_height_in"])
        s.left_margin = s.right_margin = Inches(st["margin_side_in"])
        s.top_margin, s.bottom_margin, s.footer_distance = Inches(st["margin_top_in"]), Inches(st["margin_bottom_in"]), Inches(0.39)
        self.width = round((st["page_width_in"] - 2 * st["margin_side_in"]) * 1440)
        self.style("Normal", st["body_pt"], st["text"], False, 0, 7)
        self.doc.styles["Normal"].paragraph_format.line_spacing = 1.2
        self.style("Title", st["title_pt"], st["text"], True, 0, 10)
        self.style("Heading 1", st["heading1_pt"], st["accent"], True, 16, 5.5)
        self.style("Heading 2", st["heading2_pt"], st["accent"], True, 11, 4.5)
        self.style("List Bullet", st["body_pt"], st["text"], False, 0, 4)
        zoom = self.doc.settings.element.find(qn("w:zoom"))
        if zoom is not None:
            zoom.set(qn("w:percent"), "100")
        # Current Word layout mode: table edges line up with the text margin.
        st_el = self.doc.settings.element
        compat = st_el.find(qn("w:compat"))
        if compat is None:
            compat = el("w:compat")
            nxt = next((c for c in st_el if c.tag in {qn("w:" + t) for t in ("docVars", "rsids", "themeFontLang", "clrSchemeMapping", "shapeDefaults", "decimalSymbol", "listSeparator")} or c.tag.endswith("}mathPr")), None)
            nxt.addprevious(compat) if nxt is not None else st_el.append(compat)
        for old in compat.findall(qn("w:compatSetting")):
            compat.remove(old)
        compat.append(el("w:compatSetting", name="compatibilityMode", uri="http://schemas.microsoft.com/office/word", val=15))

    def style(self, name, size, color, bold, before, after):
        s = self.doc.styles[name]
        s.font.size, s.font.bold, s.font.italic, s.font.color.rgb = Pt(size), bold, False, RGBColor.from_string(color)
        rpr = s.element.get_or_add_rPr()
        for old in rpr.findall(qn("w:rFonts")) + rpr.findall(qn("w:spacing")):
            rpr.remove(old)
        rpr.insert(0, el("w:rFonts", **{k: self.st["font"] for k in ("ascii", "hAnsi", "cs", "eastAsia")}))
        pf = s.paragraph_format
        pf.space_before, pf.space_after = Pt(before), Pt(after)
        if name.startswith(("Heading", "Title")):
            pf.keep_with_next, pf.line_spacing = True, 1.0
        ppr = s.element.get_or_add_pPr()
        for old in ppr.findall(qn("w:pBdr")):
            ppr.remove(old)

    def runs(self, par, text, size=None, color=None, bold=None, italic=None):
        text = re.sub(r"(?<=\w)'(?=\w)|(?<=s)'(?=\s)", "\u2019", text)
        text = re.sub(r'(^|[\s(])"([^"]+)"', "\\1\u201c\\2\u201d", text)
        for part in filter(None, INLINE.split(text)):
            b, it, fill = bold, italic, None
            if part.startswith("**"):
                part, b = part[2:-2], True
            elif part.startswith("[["):
                part, fill = "[" + part[2:-2] + "]", self.st["placeholder_fill"]
            elif part.startswith("*") and part.endswith("*") and len(part) > 2:
                part, it = part[1:-1], True
            r = par.add_run(part)
            r.bold, r.italic = b, it
            if size:
                r.font.size = Pt(size)
            if color:
                r.font.color.rgb = RGBColor.from_string(color)
            if fill:
                r._r.get_or_add_rPr().append(el("w:shd", val="clear", color="auto", fill=fill))
        return par

    def underline(self, par):
        ppr = par._p.get_or_add_pPr()
        bdr = el("w:pBdr")
        bdr.append(el("w:bottom", val="single", sz=12, space=8, color=self.st["accent"]))
        ppr.insert_element_before(bdr, "w:shd", "w:tabs", "w:spacing", "w:ind", "w:jc", "w:rPr")

    def widths(self, rows, opt):
        n = len(rows[0])
        if "widths" in opt:
            w = [float(x) for x in opt["widths"].split(",")]
            if len(w) != n:
                raise SystemExit(f"widths has {len(w)} values for {n} columns: {rows[0]}")
        else:
            w = []
            for c in range(n):
                col = [re.sub(r"[*\[\]]", "", r[c]) for r in rows]
                word = max((len(x) for t in col for x in t.split()), default=1)
                w.append(max(word + 3, min(60, max(map(len, col))) * 0.8, 6))
        out = [round(self.width * x / sum(w)) for x in w]
        out[-1] += self.width - sum(out)
        return out

    def table(self, head, rows, opt, bold_cols=(0,)):
        size = float(opt.get("size", self.st["table_pt"]))
        allrows = ([head] if head else []) + rows
        w = self.widths(allrows, opt)
        t = self.doc.add_table(rows=len(allrows), cols=len(w))
        t.autofit = False
        pr = t._tbl.tblPr
        for tag in ("w:tblW", "w:tblInd", "w:tblCellMar"):
            for old in pr.findall(qn(tag)):
                pr.remove(old)
        lay = pr.find(qn("w:tblLayout"))
        lay.addprevious(el("w:tblW", w=self.width, type="dxa"))
        mar = el("w:tblCellMar")
        for side, v in (("top", 90), ("left", 110), ("bottom", 90), ("right", 110)):
            mar.append(el("w:" + side, w=v, type="dxa"))
        lay.addnext(mar)
        for g, x in zip(t._tbl.tblGrid.findall(qn("w:gridCol")), w):
            g.set(qn("w:w"), str(x))
        keep = "split" not in opt and len(rows) <= KEEP_TOGETHER_ROWS
        for ri, (row, vals) in enumerate(zip(t.rows, allrows)):
            is_head = bool(head) and ri == 0
            trpr = row._tr.get_or_add_trPr()
            trpr.append(el("w:cantSplit"))
            if "tall" in opt and not is_head:
                row.height, row.height_rule = Pt(28), WD_ROW_HEIGHT_RULE.AT_LEAST
            if is_head:
                trpr.append(el("w:tblHeader"))
            for ci, (cell, val) in enumerate(zip(row.cells, vals)):
                cell.width = w[ci] * 635
                tcpr = cell._tc.get_or_add_tcPr()
                b = el("w:tcBorders")
                b.append(el("w:bottom", val="single", sz=4, space=0, color=self.st["rule"]))
                tcpr.append(b)
                if is_head:
                    tcpr.append(el("w:shd", val="clear", color="auto", fill=self.st["accent"]))
                if "tall" in opt or not head:
                    cell.vertical_alignment = VA.CENTER
                par = cell.paragraphs[0]
                par.paragraph_format.space_after, par.paragraph_format.line_spacing = Pt(0), 1.05
                par.paragraph_format.keep_with_next = is_head or (keep and ri < len(allrows) - 1)
                self.runs(par, val, size, "FFFFFF" if is_head else None,
                          True if is_head or (ci in bold_cols and "plain" not in opt) else None)

    def gap(self, points):
        par = self.doc.add_paragraph()
        par.paragraph_format.space_after, par.paragraph_format.line_spacing = Pt(0), Pt(points)

    def flow(self, lines):
        png, ratio, alt = draw_flow(lines, self.st)
        par = self.doc.add_paragraph()
        par.paragraph_format.space_after = Pt(8)
        pic = par.add_run().add_picture(io.BytesIO(png), width=Pt(self.width / 20))
        pic._inline.docPr.set("descr", alt)

    def footer(self, text):
        par = self.doc.sections[0].footer.paragraphs[0]
        self.runs(par, text + "  |  Page ", 8.5, self.st["muted"])
        r = self.runs(par, " ", 8.5, self.st["muted"]).runs[-1]
        r.text = ""
        for e in (el("w:fldChar", fldCharType="begin"), None, el("w:fldChar", fldCharType="end")):
            if e is None:
                e = OxmlElement("w:instrText"); e.text = "PAGE"
            r._r.append(e)


def draw_flow(lines, st):
    from PIL import Image, ImageDraw, ImageFont
    group, steps = "", []
    for ln in (x.replace("[[", "[").replace("]]", "]") for x in lines):
        if ln.lower().startswith("group:"):
            group = ln.split(":", 1)[1].strip(); continue
        inside = ln.startswith("*")
        title, _, text = ln.lstrip("* ").partition("|")
        steps.append((title.strip(), text.strip(), inside))
    if not 2 <= len(steps) <= 6:
        raise SystemExit("A flow needs 2 to 6 steps.")

    def font(size, bold):
        for f in (("arialbd.ttf", "Arial Bold.ttf", "DejaVuSans-Bold.ttf") if bold else ("arial.ttf", "Arial.ttf", "DejaVuSans.ttf")):
            for d in ("", "/System/Library/Fonts/Supplemental/", "C:/Windows/Fonts/"):
                try:
                    return ImageFont.truetype(d + f, size)
                except OSError:
                    pass
        raise SystemExit("No usable font found for the diagram (looked for Arial and DejaVu Sans).")

    W, pad, arrow, n = 2600, 14, 62, len(steps)
    bw = (W - 2 * pad - arrow * (n - 1)) / n
    tf, bf, img = font(50 if n < 5 else 46, True), font(39 if n < 5 else 37, False), Image.new("RGB", (10, 10))
    m = ImageDraw.Draw(img)

    def wrap(text, f):
        out, cur = [], ""
        for word in text.split():
            if cur and m.textlength(cur + " " + word, f) > bw - 44:
                out.append(cur); cur = word
            else:
                cur = (cur + " " + word).strip()
        return out + [cur] if cur else out

    wt = [(wrap(a, tf), wrap(b, bf), c) for a, b, c in steps]
    tl, bl = max(len(a) for a, _, _ in wt), max(len(b) for _, b, _ in wt)
    top = 104 if group else 16
    bh = 44 + tl * 60 + 14 + bl * 50 + 34
    H = int(top + bh + (44 if group else 16))
    img = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(img)
    A, muted, xs = "#" + st["accent"], "#" + st["muted"], [pad + i * (bw + arrow) for i in range(n)]
    idx = [i for i, s in enumerate(steps) if s[2]]
    if group and idx:
        d.rounded_rectangle((xs[idx[0]] - 12, 6, xs[idx[-1]] + bw + 12, H - 6), 26, "#F6F9FB", "#C9DAE3", 4)
        d.text((xs[idx[0]] + 14, 28), group, A, font(42, True))
    for i, (a, b, inside) in enumerate(wt):
        x, solid = xs[i], bool(group) and inside
        d.rounded_rectangle((x, top, x + bw, top + bh), 20, A if solid else ("white" if group else "#EEF4F7"), A if group else "#C9DAE3", 5)
        y = top + 40
        for t in a:
            d.text((x + bw / 2, y), t, "white" if solid else "#" + st["text"], tf, anchor="ma"); y += 60
        y = top + 44 + tl * 60 + 14
        for t in b:
            d.text((x + bw / 2, y), t, "#E3EDF2" if solid else muted, bf, anchor="ma"); y += 50
        if i < n - 1:
            ax, ay = x + bw + arrow / 2, top + bh / 2
            d.line((ax - 18, ay, ax + 16, ay), A, 8)
            d.line((ax, ay - 16, ax + 16, ay, ax, ay + 16), A, 8, joint="curve")
    buf = io.BytesIO(); img.save(buf, "PNG")
    return buf.getvalue(), H / W, "Steps: " + "; ".join(f"{a}: {b}" if b else a for a, b, _ in steps)


def main():
    ap = argparse.ArgumentParser(description="Build a styled Word file from Markdown.")
    ap.add_argument("source", type=Path); ap.add_argument("output", type=Path)
    ap.add_argument("--style", type=Path, default=ROOT / "house-style" / "style.json")
    ap.add_argument("--force", action="store_true", help="replace the output file if it exists")
    a = ap.parse_args()
    if a.output.exists() and not a.force:
        raise SystemExit(f"{a.output} already exists and may hold someone's edits. Use another name, or --force.")
    st = json.loads(a.style.read_text(encoding="utf-8"))
    meta, keys, blocks = parse(a.source.read_text(encoding="utf-8").replace("\r\n", "\n"))
    b = Builder(st)
    par = b.runs(b.doc.add_paragraph(), keys["kind"].upper(), 9, st["accent"], True)
    par.paragraph_format.space_after, par.paragraph_format.keep_with_next = Pt(3), True
    for r in par.runs:
        r._r.get_or_add_rPr().append(el("w:spacing", val=40))
    b.underline(b.doc.add_paragraph(keys["title"], style="Title"))
    shown = [(k, v) for k, v in meta if k.lower() not in ("kind", "title")]
    if shown:
        cells = [[k, v] for k, v in shown] + ([["", ""]] if len(shown) % 2 else [])
        b.table(None, [cells[i] + cells[i + 1] for i in range(0, len(cells), 2)], {"widths": "15,35,18,32"}, (0, 2))
    brk = False
    for n, (kind, val) in enumerate(blocks):
        if kind == "break":
            brk = True; continue
        if kind in ("h1", "h2"):
            par = b.runs(b.doc.add_paragraph(style=f"Heading {kind[1]}"), val)
            par.paragraph_format.page_break_before = brk or None
        elif kind == "p":
            par = b.runs(b.doc.add_paragraph(), val)
        elif kind == "bullet":
            b.runs(b.doc.add_paragraph(style="List Bullet"), val)
        elif kind == "table":
            b.table(*val)
            after = blocks[n + 1][0] if n + 1 < len(blocks) else "end"
            if after not in ("h1", "h2", "break"):
                b.gap(1 if after == "end" else 6)
        elif kind == "flow":
            b.flow(val)
        brk = False
    # A paragraph that introduces a table or flow stays with it.
    body = list(b.doc.element.body)
    for cur, nxt in zip(body, body[1:]):
        intro = nxt.tag == qn("w:tbl") or nxt.find(".//" + qn("w:drawing")) is not None
        if cur.tag == qn("w:p") and intro and "".join(cur.itertext()).strip():
            ppr = cur.get_or_add_pPr()
            if ppr.find(qn("w:keepNext")) is None:
                ppr.insert_element_before(el("w:keepNext"), "w:keepLines", "w:pageBreakBefore", "w:pBdr", "w:spacing", "w:ind", "w:jc", "w:rPr")
    b.footer(f"{keys['title']}  |  {keys['kind']}" + (f"  |  {keys['status'].split()[0]}" if keys.get("status") else ""))
    cp = b.doc.core_properties
    cp.title, cp.author, cp.comments = f"{keys['title']}: {keys['kind']}", re.sub(r"\[\[.*?\]\]", "", keys.get("author", "")), ""
    a.output.parent.mkdir(parents=True, exist_ok=True)
    b.doc.save(a.output)
    print(f"Saved {a.output}")


if __name__ == "__main__":
    main()
