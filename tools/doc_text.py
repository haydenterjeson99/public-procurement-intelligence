"""Print the text of a source file (pdf, doc, docx, xls, txt, csv).

Usage: .venv/bin/python tools/doc_text.py <file>
If a PDF has no text layer (a scan), says so: read the PDF pages as images instead.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "pipeline"))
import build  # noqa: E402

path = sys.argv[1]
text = build.extract_text(path)
if text.strip():
    print(text)
else:
    print(f"[no text layer in {os.path.basename(path)}: it is a scan; read the PDF pages as images]")
