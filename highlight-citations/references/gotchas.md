# Technical gotchas

Learned the hard way while highlighting reference PDFs for a manuscript. All examples use PyMuPDF (`import fitz`).

## 1. `search_for()` fails across a hyphenated line-wrap

If the source text wraps a word across lines with a hyphen — e.g. `"is suffi-\ncient to target"` — a search string built from the "clean" dehyphenated word (`"sufficient"`) will not match, even though visually it reads as one word. `search_for()` matches the literal extracted text, hyphen and all.

Fix: either search using the literal hyphen (`"suffi-\ncient"`), or split your target into two shorter strings on either side of the hyphen and highlight them as two adjacent spans.

Always pull the *exact* string from `page.get_text()` first — don't hand-type the sentence from what you can see in an image/preview.

## 2. Old scanned PDFs have OCR errors in the text layer

Pre-2000s scanned journal PDFs frequently have a garbled OCR text layer even when the page image looks clean: `α` → `tr` or `a`, `β` → `Ig` or `ß`, `'` → `9` (`5'-flanking` → `59-flanking`), etc. A search for the grammatically-correct sentence will silently return zero hits.

Fix: extract the actual text first (`page.get_text()`), find your target phrase by a distinctive nearby word or number (e.g. search for `"50% of control"` rather than the surrounding prose), then build the highlight string from what's actually in the text layer — errors included.

## 3. `page.get_textbox(rect)` scrambles text in multi-column layouts

Using `get_textbox(rect)` to sanity-check what's currently under an existing highlight annotation is a reasonable first pass, but in a two-column paper a rectangle at a given Y-position can span the tail of the left column and the start of the right column, producing a stitched, scrambled read-out — even though the highlight itself is positioned correctly on the page.

Don't conclude a highlight is "wrong" from a scrambled `get_textbox()` read alone. If it looks scrambled, cross-check against `page.get_text()` for that page/region before deciding to redo it.

## 4. Running headers and titles are the most common false-positive highlight

Journal pages routinely repeat the article title (or a shortened form of it) as a running header on every page. A loose or coordinate-based search will happily latch onto this instead of real content, especially across multiple pages, producing 3-7 "highlights" that are really the same title fragment repeated. This was the single most common defect found in this workflow — always check: is the highlighted text the paper's own title/header, or a real sentence from the abstract/results/discussion? If it's the former, it does not count as done.

## 5. Page 0 of a scanned/bound PDF is not always the article's own first page

Older journal PDFs scanned from bound volumes sometimes have the tail end of the *previous* article's text at the top of the nominal "page 0" of the file, with the actual target article starting partway down the page or on page 1. Don't assume `doc[0]` is guaranteed to be your paper — check the title/author line is actually present before trusting page 0's content.

## 6. Deleting a paragraph from a Word (docx) numbered list

`python-docx` has no `delete_paragraph()`. Clearing a numbered-list paragraph's text (`run.text = ""`) leaves an empty numbered bullet behind (e.g. a visible blank "9." in the rendered list) because the paragraph element — and its list numbering property — is still there.

Fix: remove the XML element entirely:
```python
para._p.getparent().remove(para._p)
```
After removing an entry from a numbered reference list, Word's own auto-numbering re-renders the remaining items as 1..N automatically — you don't need to rewrite the visible numbers, only make sure every *in-text* citation number and the physical XML paragraph order are correct.

## 7. Saving PDF edits

Use an incremental save that preserves the rest of the file and any existing encryption settings:
```python
doc.save(path, incremental=True, encryption=fitz.PDF_ENCRYPT_KEEP)
```
A plain `doc.save(path)` on an already-open/incrementally-modified doc can fail or require a full rewrite; incremental save is faster and lower-risk for "just add an annotation" edits.

## 8. Console encoding crashes on non-ASCII author names

On a Windows console using a CJK code page (gbk/cp936), `print()`-ing text containing characters like `ö`, `α`, `β`, or em/en dashes will raise `UnicodeEncodeError` and abort the script *after* the actual file-writing work has already succeeded. This is cosmetic, not a real failure — but don't let a script crash mid-loop before it's done its job.

Fix: never `print()` extracted paper text/author names directly to a Windows console. Write results to a UTF-8 file instead and read that back, or wrap stdout: `sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')` (still doesn't fix the underlying console codepage, so prefer the file-write approach for anything with non-ASCII content).

## 9. A keyword match is not the same as support for a claim

Before highlighting anything, actually read enough of the paper to confirm it states the claim — not just that it shares a topic or gene name. Two real cases from this workflow: a paper titled "ICAM-1: a master regulator..." was cited to support a statement about ICAM-2 *absence* on smooth muscle/pericytes — a full-text search showed the paper never mentions smooth muscle or pericytes at all. Another paper studying TNF-α/IL-1β regulation of ICAM-2 on endothelial cells (HUVECs) was cited for a completely different claim about ICAM-2 *tissue distribution* (smooth muscle/pericyte absence) — the paper never discusses tissue distribution outside endothelium. Both were topically adjacent (same protein family) but did not actually support the specific claim attached to them. Flag these rather than force a highlight onto the closest-sounding paragraph.
