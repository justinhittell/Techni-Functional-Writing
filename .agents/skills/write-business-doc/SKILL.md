---
name: write-business-doc
description: Writes or updates a functional document or an engineering requirements document (ERD) for a tool, report, integration or Oracle configuration, and produces a styled Word file ready for sign-off that also opens in Google Docs. Use when the user asks for a functional doc, FDD, BRD, ERD, technical spec or sign-off document, wants something already built to be documented, or has edited one of these documents and wants the source or the build updated to match.
---

# Write a business document

The reader is a functional approver. The document describes what was built, accurately and plainly, and shows the decisions that matter. The person asking is the author and vouches for it.

Read `house-style/writing.md` before writing. Commands run from the project folder.

## Write a new document

1. **Study what exists.** Read the code, configuration, sample inputs and outputs, and any notes. Prefer running the thing to reading about it. Use a copy and made-up data, never the original folder. If there are several copies, find the newest and say which one you documented.
2. **Ask only what you cannot find out**, one question at a time, with your suggested answer. Usually that is why it was needed, who owns it, and the reasons behind decisions.
3. **Copy the template** from `templates/functional.md` or `templates/erd.md` to `work/<name>/`, and fill it in. `examples/workflow-workbook/` shows both finished. Drop a section that does not apply only after telling the user.
4. **Test the claims.** Every requirement needs a test scenario. Run what you can and record the real result: Passed, Failed, Not run, or Known limit. Never write Passed for something you did not run. If it connects to a live system, test against a local stand-in that returns made-up data, say so in the document, and list the live run as Not run.
5. **Check:** `python tools/check_doc.py work/<name>/functional.md`. Fix every error and look at every warning.
6. **Build:** `python tools/build_docx.py work/<name>/functional.md "work/<name>/<Title> - Functional Document.docx"`
7. **Look at every page** (Word or LibreOffice to PDF, then images). Fix split tables, crowded columns and mostly empty pages. `widths=` and `<!-- pagebreak -->` are in the notes at the top of `tools/build_docx.py`.
8. **Review with fresh eyes.** Reread the finished pages as the approver, without the notes. Could they explain what it does, what it does not do, and what they are accepting? Does anything contradict the build or the other document? Fix what fails.
9. **Hand over** with the items still to fill in, anything untested, and anything surprising found along the way.

## What must be right

- **Document the build as it is.** If it falls short of what was wanted, or of its own user guide, say so under Known limits. Do not describe planned behavior as working.
- **Unknowns stay visible.** Write `[[what is needed]]`, which prints highlighted. Never invent a name, reason, date or test result.
- **Decisions:** what was decided, and the effect on the business. Look for the reason in the project's notes, requirements and commit history, then ask. Drop the Reason column if none can be confirmed.
- **Field mapping (ERD):** every output field, the object it comes from, and the source field by its exact name. Mark derived fields. Confirm it by tracing distinct values through, or by looking up the object, not from memory.
  - Report: column, table or view, database column
  - Integration: target field, source object, source field, transformation. Cover the request and the response, and list the services and operations it calls
  - Fast Formula: input or output, database item or input value, meaning
  - Configuration: setting, setup object, value
- **Private data stays out:** client names, real employees, emails, IDs, hosts and credentials. Use made-up examples and say that they are.

## Update a document someone edited

Their edited file is the truth. Never overwrite it.

1. Rebuild the last source to a temporary file, then list their changes: `python tools/read_docx.py EDITED.docx --against REBUILT.docx`. For a Google Doc, download it as Word first. Read any comments and tracked changes too.
2. Carry every change into the source as they wrote it. If a change conflicts with the build, point it out and leave their wording.
3. If they want the build changed to match, list the behavior changes first, make them, rerun the affected tests, and update the results.
4. Build to a new file name. The builder refuses to replace a file unless told to.

Do not suggest version numbers or a change log. Add them only when the user asks.
