import sys,re
from pypdf import PdfReader
for i,p in enumerate(PdfReader(sys.argv[1]).pages,1):
    for l in (p.extract_text() or "").split("\n"):
        if re.search(sys.argv[2],l,re.I): print(i,l)
