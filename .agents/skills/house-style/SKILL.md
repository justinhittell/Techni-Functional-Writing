---
name: house-style
description: Applies the house writing and visual style to business documents, and changes that style. Use when the user asks to edit, tighten or review the wording of a document, says a document sounds like AI, is too long or looks wrong, or wants to change fonts, colors, spacing, wording rules or the standard sections.
---

# House style

| File | Controls |
|---|---|
| `house-style/writing.md` | Wording, tone and structure, with examples |
| `house-style/style.json` | Font, colors, sizes and margins in the Word file |
| `house-style/checks.json` | Banned wording, required sections and limits the checker enforces |
| `templates/` | Starting outline for each document |

## Apply it to a document

1. Read `house-style/writing.md`.
2. Edit the Markdown source, not the Word file. If there is only a Word file, `python tools/read_docx.py FILE.docx` turns it into Markdown. Add the front matter and any diagram back by hand.
3. Keep every fact, number, ID, condition and limit. Shorten by removing repetition, not meaning.
4. Leave the author's own sentences alone unless asked to change them. Point out problems instead.
5. Run `python tools/check_doc.py SOURCE.md`, rebuild to a new file, and look at the pages.
6. Tell the user about anything removed.

## Change the style

When the user corrects the style, fix the document, then record the rule so it sticks:

- A wording preference goes in `writing.md` as one line, with a before and after if it helps.
- If a script can catch it, also add a pattern to `checks.json`.
- A visual change goes in `style.json`. A section change goes in `templates/` and in `required_sections`.

Then rebuild both files in `examples/workflow-workbook/` to a temporary folder and look at them, because a style change affects every document.
