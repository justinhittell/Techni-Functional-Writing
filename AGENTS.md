# Technical Writing

Produces functional documents and ERDs that a business approver can read and sign. Markdown source in, styled Word file out, opened in Word or Google Docs.

- `.agents/skills/` holds the skills: `write-business-doc`, `house-style`, `ingest-work-style`. `.claude/skills` is a link to the same folder.
- `house-style/` and `templates/` define how documents read and look. `examples/` holds a finished pair.
- `tools/` runs from a virtual environment in `.venv`. To create it: `python3 -m venv .venv`, then `.venv/bin/pip install -r tools/requirements.txt` (on Windows, `.venv\Scripts\pip`). Where a skill says `python`, use the one in `.venv`.
- Documents in progress go in `work/`, sample documents in `ingest/`. Git skips `ingest/`, because it holds a company's own documents.
- Never overwrite a Word file someone may have edited. Never put client data in a document, example or template.
