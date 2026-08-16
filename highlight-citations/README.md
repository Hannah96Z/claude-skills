# highlight-citations

A [Claude Code](https://claude.com/claude-code) Skill that precisely highlights, in each reference PDF, the exact sentence that supports the specific claim it's cited for in a manuscript — and flags citations whose source paper doesn't actually support that claim.

## The problem this solves

When you (or an AI) add a citation to a manuscript, it's easy to end up with a "highlight" on the reference PDF that's really just the paper's own title, or a passage that only shares a topic with the claim rather than actually stating it. This skill was built after repeatedly hitting exactly that: highlights that looked done but conveyed nothing, and citations that were topically adjacent but didn't actually say what they were cited for (e.g., a review titled "ICAM-1: a master regulator..." cited to support a claim about ICAM-2 *absence* on smooth muscle — the paper never mentions smooth muscle at all).

## What it does

- Reads a manuscript, extracts every in-text citation and the specific claim each one is attached to.
- For each citation, searches the actual reference PDF for the sentence that states that claim — not a keyword match, not the title.
- Adds a real PDF highlight annotation on exactly that sentence.
- If no supporting sentence exists in the paper, it says so and asks you how to handle it (remove / relocate / leave) instead of forcing a highlight onto the nearest related paragraph.
- Renumbers citations, the reference list, and the PDF filenames together when something is removed, so numbering stays consistent throughout.

## Contents

- `SKILL.md` — the skill definition Claude Code loads (workflow, when to trigger, output format)
- `references/gotchas.md` — hard-won technical notes: OCR errors in old scanned PDFs, hyphenated line-wraps breaking text search, multi-column text-extraction artifacts, running-header false positives, Word numbered-list deletion, PDF incremental saves, Windows console encoding crashes
- `scripts/highlight_pdf_quote.py` — CLI: highlight one or more exact text snippets in a PDF
- `scripts/audit_pdf_highlights.py` — CLI: list every existing highlight (and its text) across one PDF or a folder of PDFs, for before/after review

## Requirements

```
pip install pymupdf python-docx
```

## Usage

This is a Claude Code Skill — drop the `highlight-citations/` folder into a project's `.claude/skills/` directory (or a user-level skills directory) and it becomes available automatically; Claude loads `SKILL.md` when the task matches (e.g. "标记引用", "highlight the supporting quote for reference 3", "check that this citation actually supports the claim").

The two scripts can also be run standalone:

```bash
# Highlight exact text in a PDF
python scripts/highlight_pdf_quote.py --pdf paper.pdf --target "the exact sentence to highlight" --reset

# Audit existing highlights in a folder of reference PDFs
python scripts/audit_pdf_highlights.py --folder ./refs --report audit.txt
```

## License

MIT (or whatever you prefer — this was distilled from a personal workflow, do with it as you like).
