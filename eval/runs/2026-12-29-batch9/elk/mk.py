import json,glob,os
R='eval/runs/2026-12-29-batch9/elk'
reqs=[json.loads(l) for l in open(R+'/searches.jsonl')]
U='https://countyofelkpa.gov/'
info={'Minutes-6.18.26':('minutes','Commissioners minutes, June 18, 2026','PDF page 1, New Business item 3: one-year Pictometry/EagleView contract, $2,500.00 per year, approved','yes'),
'/2016.pdf':('minutes','Compiled commissioners minutes 2016','no imagery terms in the text layer; some blank (scanned) pages not read','no'),
'/2017.pdf':('minutes','Compiled commissioners minutes 2017','no imagery terms in the text layer; some blank pages not read','no'),
'/2018.pdf':('minutes','Compiled commissioners minutes 2018','no imagery terms; June 5, 2018 has a GIS consulting proposal (Mission Critical Partners, not imagery)','no'),
'/2019.pdf':('minutes','Compiled commissioners minutes 2019 (scan, 63 pages)','OCR pages 26-33 only: no hit','no'),
'/2020.pdf':('minutes','Compiled commissioners minutes 2020 (scan, 70 pages)','OCR pages 29-38 only: no hit','no'),
'/2021.pdf':('minutes','Compiled commissioners minutes 2021 (mostly scan, 69 pages)','OCR pages 29-36 only: no hit','no'),
'/2022.pdf':('minutes','Compiled commissioners minutes 2022 (102 pages, partly scan)','no hit in text pages; pages 2-26, 46, 63-102 not read','no'),
'/2023.pdf':('minutes','Compiled commissioners minutes 2023 (scan, 88 pages)','OCR pages 37-44 and 46 only: no hit','no'),
'2026-Budget':('budget','2026 proposed budget','Assessment computer software line 010-401306-32065; no vendor named','partial'),
'2025-BUDGET':('budget','2025 approved budget','Assessment computer software line $15,000.00; no vendor named','partial'),
'Budget-2027':('budget','2027 budget projections','Assessment computer software line $127,257.00; no vendor named','partial')}
saved={}
for f in glob.glob(R+'/raw/*'):
    pass
out=[]
import hashlib
for q in reqs:
    u=q.get('url','')
    if not u or q.get('tool')=='robots.txt' or u.endswith('robots.txt'): continue
    path=q.get('saved') or q.get('path')
    k=next((k for k in info if k in u),None)
    if k: st,t,w,us=info[k]
    elif 'Minutes' in u: st,t,w,us='minutes','Commissioners minutes '+u.split('Minutes-')[-1][:-4],'no imagery terms','no'
    else: st,t,w,us='web page',u.rstrip('/').split('/')[-1],'navigation page','partial'
    txt=path+'.txt' if path and os.path.exists(path+'.txt') else (path+'.sel.txt' if path and os.path.exists(path+'.sel.txt') else None)
    scan=any(x in u for x in ('2019.pdf','2020.pdf','2021.pdf','2023.pdf')) or (bool(txt) and '[OCR page' in open(txt).read())
    out.append(dict(url=u,publisher='Elk County, PA',source_type=st,title=t,date_found='2026-12-29',robots_txt='allowed',saved=path,text=txt,scan=scan,what_it_seems_to_contain=w,useful=us))
open(R+'/sources.jsonl','w').write(''.join(json.dumps(o)+'\n' for o in out))
print(len(out),sum(1 for o in out if not o['saved']))
