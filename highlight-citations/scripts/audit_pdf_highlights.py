"""
List every highlight annotation in a PDF (or a whole folder of PDFs), with the
approximate text under each one, for a quick before/after sanity check.

Usage:
    python audit_pdf_highlights.py --pdf path/to/file.pdf --report out.txt
    python audit_pdf_highlights.py --folder path/to/refs_dir --report out.txt

Always writes to a file (UTF-8) rather than stdout, since author names / Greek
letters routinely crash a Windows gbk console mid-script (see gotchas.md #8).

Note: get_textbox(rect) can scramble text in multi-column layouts (gotchas.md #3).
Treat this as a coarse check, not proof a highlight is wrong.
"""
import argparse
import os
import fitz  # PyMuPDF


def audit_pdf(pdf_path):
    doc = fitz.open(pdf_path)
    lines = []
    total = 0
    for pnum in range(len(doc)):
        page = doc[pnum]
        annots = list(page.annots() or [])
        if not annots:
            continue
        lines.append(f"  page {pnum}: {len(annots)} annotation(s)")
        for a in annots:
            txt = page.get_textbox(a.rect)
            lines.append(f"    - {txt!r}")
            total += 1
    return total, lines


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--pdf", help="Single PDF file to audit")
    g.add_argument("--folder", help="Folder of PDFs to audit (non-recursive)")
    ap.add_argument("--report", required=True, help="UTF-8 file path to write the report to")
    args = ap.parse_args()

    if args.pdf:
        targets = [args.pdf]
    else:
        targets = sorted(
            os.path.join(args.folder, f)
            for f in os.listdir(args.folder)
            if f.lower().endswith(".pdf")
        )

    out_lines = []
    grand_total = 0
    for path in targets:
        total, lines = audit_pdf(path)
        grand_total += total
        out_lines.append(f"{'=' * 10} {os.path.basename(path)} ({total} highlight(s))")
        out_lines.extend(lines)
        out_lines.append("")

    out_lines.append(f"TOTAL highlights across {len(targets)} file(s): {grand_total}")

    with open(args.report, "w", encoding="utf-8") as f:
        f.write("\n".join(out_lines) + "\n")


if __name__ == "__main__":
    main()
