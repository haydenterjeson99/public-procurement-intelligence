import json,re,os,glob
R=os.path.dirname(os.path.abspath(__file__)); rel='eval/runs/2026-12-21-batch3/steuben/'
entries=[json.loads(l) for l in open(R+'/searches.jsonl')]
info={
'a0132a22':('Public Safety & Corrections Committee minutes, 2014 volume (meeting 2014-12-01)','PDF p.44: renew Pictometry, $251,492.14 total over three years; ChangeFinder','yes'),
'0912b12c':('Public Safety & Corrections Committee minutes, 2020 volume (meeting 2020-07-06)','PDF p.38: second annual Pictometry license payment $122,831.13','yes'),
'a08a5139':('Public Safety & Corrections Committee minutes, 2021 volume (meeting 2021-06-07)','PDF p.36: EagleView annual license payment $122,256.27','yes'),
'7bc6d9de':('Public Safety & Corrections Committee minutes 2024-08-05','PDF pp.2-3: EagleView one-year renewal $8,290; flight to be recommended for 2025, about $350,000','yes'),
'043f381d':('Public Safety & Corrections Committee minutes, 2024 volume','PDF pp.43-44: copy of the 2024-08-05 $8,290 item (same purchase, count once)','partial'),
'1ab19cf9':('Real Property Tax Service summary annual report 2025','revenue from aerial overlays and maps only; no purchase','no'),
'7230651c':('Real Property Tax Service annual report 2025','revenue from aerial overlays and maps only; no purchase','no'),
'bcc22b90':('County Quick Links','link to EagleView/Pictometry; no purchase data','partial'),
}
out=[]
for e in entries:
    if e.get('tool')!='fetch' or e.get('blocked') or not e.get('saved'):
        if e.get('tool')=='fetch' and e.get('blocked'):
            out.append(dict(url=e['url'],publisher='Steuben County',source_type='site search',title='site search',date_found='2026-12-21',robots_txt=e['reason'],saved=None,text=None,scan=False,what_it_seems_to_contain='not fetched (blocked)',useful='no'))
        continue
    k=e['sha256_16'][:8]
    t,w,u=info.get(k,(e.get('note') or 'page','no Pictometry/EagleView mention found','no'))
    out.append(dict(url=e['url'],publisher='Steuben County',source_type='minutes' if '/ViewFile/' in e['url'] else 'web page or report',title=t,date_found='2026-12-21',robots_txt=e['robots'],saved=e['saved'],text=e.get('text'),scan=bool(e.get('scan')),what_it_seems_to_contain=w,useful=u))
open(R+'/sources.jsonl','w').write(''.join(json.dumps(o)+'\n' for o in out))
ws=sum(e.get('tool')=='web search' for e in entries); f=sum(e.get('tool')=='fetch' for e in entries); rb=sum(e.get('tool')=='robots.txt' for e in entries)
print(ws,f,rb,len(out))
