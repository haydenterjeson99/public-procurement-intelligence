import re,sys,glob,os
P=re.compile(r'pictometry|eagle ?view|ortho-? ?imag|orthoimag|orthophoto|aerial (imag|photo|map|fl)|nearmap|sanborn|oblique|planimetric|fly-?over',re.I)
for f in sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)),'raw','*.txt'))):
    pages=open(f,errors='ignore').read().split('\f')
    for i,p in enumerate(pages,1):
        L=p.split('\n')
        for n,l in enumerate(L):
            if P.search(l): print(os.path.basename(f)[:8],'pages',len(pages),'p',i,'L',n+1,l.strip()[:170])
