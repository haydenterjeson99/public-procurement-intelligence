import re,glob,os,subprocess
R=os.path.dirname(os.path.abspath(__file__))
ids={l.split()[1].split('/')[-1]:l.split()[0] for l in open(R+'/notebooks.txt')}
pat=re.compile(r'(?i)pictometr|eagle ?view|orthoimag|orthophot|aerial (imag|photo)|oblique|planimetric')
def pages(p):
    t=subprocess.run(['pdftotext','-layout',p,'-'],capture_output=True,text=True).stdout
    if t.strip(): return t.split('\f'),''
    s=re.split(r'===== \[OCR page \d+\] =====',open(p+'.txt').read())[1:]
    return s,'OCR'
for p in sorted(glob.glob(R+'/raw/*.pdf'),key=lambda p:ids.get(os.path.basename(p),'')[4:8]+ids.get(os.path.basename(p),'')[:4]):
    b=os.path.basename(p); pg,o=pages(p)
    for i,x in enumerate(pg,1):
        ms=list(pat.finditer(x))
        if ms:
            s=re.sub(r'\s+',' ',x); m=pat.search(s)
            print(ids.get(b,'-'),b[:16],o,'p%d/%d'%(i,len(pg)),len(ms),'|',s[max(0,m.start()-200):m.end()+200])
