import glob,re,json,sys
m={}
for l in open('eval/runs/2026-12-22-batch4/metrocog/searches.jsonl'):
    e=json.loads(l)
    if e.get('text'): m[e['text']]=e['url']
pat=re.compile(r'ortho|aerial|planimet|pictometry|eagle ?view|nearmap|lidar|li-dar|oblique|fly ?over|flyover|flight',re.I)
for t,u in sorted(m.items(),key=lambda x:x[1]):
    pages=open(t).read().split('\f')
    hits=[(i+1,p) for i,p in enumerate(pages) if pat.search(p)]
    if hits:
        print('##',u.split('metrocogct.gov')[-1].split('/')[-2] if u.endswith('/') else u, t.split('/')[-1], len(pages),'pages', [h[0] for h in hits])
        if len(sys.argv)>1:
            for i,p in hits:
                last=-1000
                for x in pat.finditer(p):
                    if x.start()-last>500:
                        print(f'  p{i}:',re.sub(r'\s+',' ',p[max(0,x.start()-300):x.start()+450])); last=x.start()
