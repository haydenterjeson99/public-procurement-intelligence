import sys,re
from pypdf import PdfReader
pat=re.compile(r'ortho|aerial|planimet|pictometry|eagle ?view|nearmap|lidar|oblique|flight',re.I)
for f in sys.argv[1:]:
    import glob
    p=glob.glob('eval/runs/2026-12-22-batch4/metrocog/raw/'+f+'*.pdf')[0]
    pg=[(x.extract_text() or '') for x in PdfReader(p).pages]
    hit=[i+1 for i,t in enumerate(pg) if pat.search(t)]
    print('\n####',f,len(pg),'pages; hits',hit,'chars',sum(map(len,pg)))
    for i in hit:
        t=re.sub(r'\s+',' ',pg[i-1]); m=pat.search(t); print(f'-- p{i}:',t[max(0,m.start()-400):m.start()+1800])
