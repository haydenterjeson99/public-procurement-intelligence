import json,re,sys
ids={}
for l in open('eval/runs/2026-12-23-batch5/livingston/searches.jsonl'):
    e=json.loads(l)
    if 'text' in e and 'saved' in e: ids[e['text']]=e['url']
from pypdf import PdfReader
pat=re.compile(r'aerial\s+(?!hydraulic|bucket|lift|ladder|unmanned|spray|vehicle)\w+|ortho\s*-?(imag|photo)|orthos?\b(?!ped|dont)|pictometry|eagle\s?view|oblique|planimetric|imagery|lidar|sanborn(?! street)|change\s?find',re.I)
for t,u in ids.items():
    pdf=t[:-4]
    r=PdfReader(pdf)
    print('==',u,pdf,len(r.pages))
    for i,p in enumerate(r.pages,1):
        x=p.extract_text() or ''
        for m in list(pat.finditer(x))[:3]:
            print(f' p{i}: '+re.sub(r'\s+',' ',x[max(0,m.start()-150):m.end()+150]))
