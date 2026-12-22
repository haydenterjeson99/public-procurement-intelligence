import glob,re
terms=['pictometry','eagleview','nearmap','sanborn','orthoimag','orthophoto','orthodigital','oblique','aerialimag','aerialphot','aerialmap','planimetr','changedetect','lidar','flyover','imagery']
for f in sorted(glob.glob('eval/runs/2026-12-21-batch3/broome/raw/*.txt')):
    s=open(f,errors='ignore').read()
    idx=[i for i,c in enumerate(s) if not c.isspace()]
    c=''.join(s[i] for i in idx).lower()
    n={}
    for t in terms:
        for m in re.finditer(t,c):
            p=idx[m.start()]
            n[t]=n.get(t,0)+1
            if n[t]<=5: print(f.split('/')[-1][:8],t,'line',s.count('\n',0,p)+1,'page',s.count('\f',0,p)+1,'|',' '.join(s[max(0,p-150):p+200].split()))
    print(f.split('/')[-1][:8],n)
