import sys,re,pypdf,logging
logging.disable(logging.CRITICAL)
pat=re.compile(sys.argv[2],re.I)
for i,p in enumerate(pypdf.PdfReader(sys.argv[1]).pages):
    t=p.extract_text() or ""
    for m in pat.finditer(t):
        print("p",i+1,"|",re.sub(r"\s+"," ",t[max(0,m.start()-200):m.end()+300]))
