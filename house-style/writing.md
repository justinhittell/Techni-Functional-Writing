# Writing style

For business readers who need to understand and sign off. Plain, specific and short.

## Rules

- **No taglines, slogans or subtitles.** The document type and the title are enough.
- **Headings are plain labels:** Requirements, Key decisions, Known limits. No questions and no sentences.
- **Do not explain the approval.** The sign-off table is enough. Do not list what a signature means.
- **Lead with what it does.** The summary says what it is, what it produces and what it does not touch, in a few sentences.
- **Say it once.** Put it in the section where the reader will look for it.
- **Use the reader's words.** Explain an Oracle or technical term the first time, or leave it out. Exact field and object names belong in the ERD's field mapping.
- **State limits plainly,** with the effect on the reader and what to do about it.
- **Requirements describe behavior someone can check.** One behavior each, starting with a verb.
- **Short sentences.** No em dashes. No marketing words. Avoid "not just X but Y" and groups of three for effect.
- **Tables for things with the same parts,** such as requirements, decisions, tests and fields. Sentences for explanations.

## Examples

| Instead of | Write |
|---|---|
| Oracle approval rules, in an Excel workbook people can read. | *(leave it out)* |
| What you are approving | Requirements |
| The tool provides robust handling of missing data. | Label a step "Unresolved ruleset" when its rules are missing from the export. |
| The system shall support exports. | Create one workbook for each Oracle export file in the Input folder. |
| Some edge cases may not be covered. | Rules switched off in Oracle appear with nothing to mark them. Check Oracle before relying on a rule. |

## Conventions

- IDs: FR for requirements, D for decisions, TS for test scenarios, OQ for open questions. Numbers match between the two documents.
- Dates: December 24, 2026.
- Test results: Passed, Failed, Not run, Known limit.
- Highlighted brackets mark what a person still has to fill in.
