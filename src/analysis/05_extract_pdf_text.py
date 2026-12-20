"""Extract text from a PDF page by page (read-only) into a text file with
'=== PDF PAGE n ===' markers, so findings can be cited by PDF page.

Usage: python -I 05_extract_pdf_text.py <in.pdf> <out.txt>
"""
import sys

from pypdf import PdfReader

r = PdfReader(sys.argv[1])
with open(sys.argv[2], "w", encoding="utf-8") as fh:
    for i, p in enumerate(r.pages, 1):
        try:
            t = p.extract_text() or ""
        except Exception as e:  # keep going; record the failure
            t = f"[EXTRACTION ERROR: {e}]"
        fh.write(f"\n=== PDF PAGE {i} ===\n{t}\n")
print("pages:", len(r.pages))
