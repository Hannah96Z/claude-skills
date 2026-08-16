"""
Highlight one or more exact text snippets in a PDF.

Usage:
    python highlight_pdf_quote.py --pdf path/to/file.pdf --target "exact sentence" [--target "another sentence"] [--reset]

Notes:
    - Targets must match the PDF's extracted text layer exactly (see references/gotchas.md
      in the parent skill for OCR / hyphenation caveats). Pull targets from page.get_text()
      first, don't hand-type a "clean" version of the sentence.
    - Reports which targets were found so a silent miss is never invisible.
    - Saves with an incremental, encryption-preserving write.
"""
import argparse
import sys
import fitz  # PyMuPDF


def highlight_quotes(pdf_path, targets, reset=False):
    doc = fitz.open(pdf_path)

    removed = 0
    if reset:
        for page in doc:
            for annot in list(page.annots() or []):
                page.delete_annot(annot)
                removed += 1

    results = []
    total_hits = 0
    for target in targets:
        found = False
        hits_for_target = 0
        for page in doc:
            rects = page.search_for(target)
            for r in rects:
                annot = page.add_highlight_annot(r)
                annot.update()
                hits_for_target += 1
                found = True
        results.append((target, found, hits_for_target))
        total_hits += hits_for_target

    if total_hits > 0:
        doc.save(pdf_path, incremental=True, encryption=fitz.PDF_ENCRYPT_KEEP)

    return removed, results, total_hits


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--pdf", required=True, help="Path to the PDF file")
    ap.add_argument("--target", action="append", required=True,
                     help="Exact text snippet to highlight; repeat for multiple targets")
    ap.add_argument("--reset", action="store_true",
                     help="Remove all existing highlight annotations before adding new ones")
    ap.add_argument("--report", default=None,
                     help="Optional UTF-8 file path to write a results report to "
                          "(recommended on Windows consoles with non-ASCII targets)")
    args = ap.parse_args()

    removed, results, total_hits = highlight_quotes(args.pdf, args.target, reset=args.reset)

    lines = []
    if args.reset:
        lines.append(f"removed {removed} existing annotation(s)")
    for target, found, hits in results:
        status = f"FOUND ({hits} span(s))" if found else "NOT FOUND"
        lines.append(f"[{status}] {target[:80]}")
    lines.append(f"total new highlighted spans: {total_hits}")
    report = "\n".join(lines)

    if args.report:
        with open(args.report, "w", encoding="utf-8") as f:
            f.write(report + "\n")
    else:
        # best-effort console print; wrap stdout to avoid crashing on non-ASCII
        try:
            import io
            sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
        except Exception:
            pass
        print(report)


if __name__ == "__main__":
    main()
