#!/usr/bin/env python3
"""Check a document's Markdown source before it is built or shared.

Usage: python tools/check_doc.py SOURCE.md [--style-rules house-style/checks.json]
Errors must be fixed. Warnings need a look. Exit code 1 when there are errors.
"""
import argparse, json, re, sys
from pathlib import Path
from build_docx import parse, ROOT


def main():
    ap = argparse.ArgumentParser(description="Check a document source.")
    ap.add_argument("source", type=Path)
    ap.add_argument("--style-rules", type=Path, default=ROOT / "house-style" / "checks.json")
    a = ap.parse_args()
    cfg = json.loads(a.style_rules.read_text(encoding="utf-8"))
    raw = a.source.read_text(encoding="utf-8").replace("\r\n", "\n")
    meta, keys, blocks = parse(raw)
    errors, warns = [], []
    kind = "erd" if re.search(r"engineering|erd|technical", keys["kind"], re.I) else "functional"

    heads = [v for k, v in blocks if k == "h1"]
    for need in cfg["required_sections"][kind]:
        if not any(re.search(need, h, re.I) for h in heads):
            errors.append(f"Missing section: {need.replace('|', ' or ')}")
    prose = "\n".join(ln for ln in raw.split("---", 2)[2].splitlines() if not ln.startswith("<!--"))
    for pat, why in cfg["banned"].items():
        for m in re.finditer(pat, prose, re.I):
            errors.append(f"{why}: \"{prose[max(0, m.start() - 25):m.end() + 25]}\"".replace("\n", " "))
    for h in heads + [v for k, v in blocks if k == "h2"]:
        if len(h.split()) > cfg["max_heading_words"] or h.rstrip().endswith(("?", ".", "!", ":")):
            errors.append(f"Heading should be a short plain label: \"{h}\"")
    if blocks and blocks[0][0] != "h1":
        errors.append("Text before the first heading reads as a tagline. Move it into Summary or remove it.")
    for pat, why in cfg["private"].items():
        for m in sorted(set(re.findall(pat, prose))):
            warns.append(f"{why}: {m}")

    # IDs: defined once in a table's first column, and every one mentioned must exist.
    defined = {}
    for k, v in blocks:
        if k != "table":
            continue
        head, rows, _ = v
        for r in rows:
            m = re.fullmatch(r"\*{0,2}([A-Z]{1,3})-(\d+)(?: to \1-(\d+))?\*{0,2}", r[0])
            if m:
                for n in range(int(m[2]), int(m[3] or m[2]) + 1):
                    defined.setdefault(f"{m[1]}-{n}", []).append(head)
            if kind == "functional" and re.match(r"\*{0,2}FR-\d", r[0]) and not re.search(r"TS-\d", " ".join(r[1:])):
                warns.append(f"{r[0]} has no test scenario")
    for i, places in defined.items():
        if len(places) > 1:
            errors.append(f"{i} is defined {len(places)} times")
    used = {f"{p}-{n}" for p, n in re.findall(r"\b(FR|TS|OQ|D)-(\d+)\b", prose)}
    for i in sorted(used - set(defined)):
        errors.append(f"{i} is mentioned but not defined in a table")
    todo = re.findall(r"\[\[(.+?)\]\]", raw)
    if keys.get("status", "").lower().startswith(("final", "approved")) and todo:
        errors.append(f"Status is final but {len(todo)} items are still to fill in")
    for sent in (x for k, v in blocks if k in ("p", "bullet") for x in re.split(r"(?<=[.!?])\s+", v)):
        if len(sent.split()) > cfg["max_sentence_words"]:
            warns.append(f"Long sentence ({len(sent.split())} words): \"{' '.join(sent.split()[:9])}...\"")

    for e in errors:
        print("ERROR   " + e)
    for w in warns:
        print("CHECK   " + w)
    if todo:
        print(f"TO FILL {len(todo)}: " + "; ".join(todo))
    print(f"{len(errors)} errors, {len(warns)} to check")
    sys.exit(bool(errors))


if __name__ == "__main__":
    main()
