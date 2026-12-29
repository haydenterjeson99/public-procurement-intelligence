import json
R='eval/runs/2026-12-29-batch10/perry/'
log=[json.loads(l) for l in open(R+'searches.jsonl')]
info={ # url fragment: (source_type,title,contains,useful)
'aerial-photography-rfp':('rfp','Request for Proposal for Aerial Photography (2024-10-14)','p1 flights 2025-2027, 6 in 550 sq mi, 3 in 30 sq mi; p4 payment schedule in three annual parts; p5 bid form','yes'),
'11.18.24':('minutes','Commissioners General Session, November 18, 2024','p2: one proposal, Pictometry dba Eagleview, $158,640; previous flight 2022; p3 public comment','yes'),
'01.06.25':('minutes','Commissioners General Session, January 6, 2025','p1: unanimous vote approving Pictometry/Eagleview agreement, $157,337.01; p2 comment','yes'),
'01.27.25':('minutes','Commissioners General Session, January 27, 2025','p2: public questions about aerial photography; no amount','partial'),
'2027-Approved':('budget','2027 Approved Budget Package','p53: Tax Assessment SERV:CONTRACT/FLIGHT 2025 actual 52,446, 2026 and 2027 budget 52,446; Pictometry line; p26 capital narrative','yes'),
'2026-Final':('budget','2026 Final Budget Package','p53: flight and Pictometry lines, 2023-2024 actuals; p26 capital narrative mentions aerial imaging','yes'),
'Approved-2024':('budget','Approved 2024 Budget','p11: SERV:CONTRACT/PICTOMETRY 1,100','partial'),
'eagleview.com':('vendor page','Perry County Times: Tax Appeals (EagleView, 2017-07-31)','county assessor uses Pictometry imagery from EagleView; vendor page, not an official record, no price','partial'),
'fiscal-department':('index','Fiscal Department page','links to budgets and financial statements','partial'),
}
seen=set(); out=[]
for e in log:
    if e.get('tool')!='fetch' or not e.get('saved') or e['url'] in seen: continue
    seen.add(e['url']); u=e['url']
    k=next((v for f,v in info.items() if f in u),None)
    if not k:
        k=('minutes' if 'inutes' in u else 'web page', u.rstrip('/').split('/')[-1], 'no imagery purchase found (keyword search)' if u.endswith('.pdf') else 'navigation page', 'no')
    out.append({'url':u,'publisher':'EagleView' if 'eagleview' in u else 'Perry County, Pennsylvania','source_type':k[0],'title':k[1],'date_found':'2026-12-29','robots_txt':e.get('robots'),'saved':e['saved'],'text':e.get('text'),'scan':bool(e.get('scan')),'what_it_seems_to_contain':k[2],'useful':k[3]})
open(R+'sources.jsonl','w').write(''.join(json.dumps(x)+'\n' for x in out))
from collections import Counter
print(len(out),Counter(x['useful'] for x in out), [x['url'] for x in out if x['scan']], [ (e['url'],e.get('status')) for e in log if e.get('blocked') or str(e.get('status'))=='404'])
