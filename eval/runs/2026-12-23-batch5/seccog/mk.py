import json,sys
R=sys.argv[1]
log=[json.loads(l) for l in open(R+'/searches.jsonl')]
rows=[]
def info(url):
    u=url
    if u.endswith('/'): pass
    base='SECCOG'
    if 'cteco' in u: return ('UConn CT ECO','web page','2016 flight: managed by CRCOG for all nine COGs, funded by OPM with CTDOT and DESPP contributions; no SECCOG share or amount','partial')
    if '/aud_' in u: return (base,'audit','OPM RPIP grants listed (property survey index, Nutmeg network, shared services); no imagery found','no')
    if '/ar_' in u or 'annualreport' in u: return (base,'annual report','no imagery or lidar wording found','no')
    if 'upwp' in u.lower() and '/archives/' in u: return (base,'work program','no imagery or lidar wording found','no')
    if 'board' in u or 'march-16' in u or 'january-1' in u: return (base,'agenda','2018 to 2022 agenda (CTCOG, JLUS or board); no imagery found','no')
    if u.endswith('.xml'): return (base,'sitemap','document URL list','partial')
    return (base,'web page','navigation; no imagery wording tied to a purchase','no')
for e in log:
    if e.get('tool')=='fetch' and e.get('saved'):
        pub,typ,what,useful=info(e['url'])
        rows.append({'url':e['url'],'publisher':pub,'source_type':typ,'title':e.get('note'),'date_found':'2026-12-23','robots_txt':e['robots'],'saved':e['saved'],'text':e.get('text'),'scan':bool(e.get('scan')),'what_it_seems_to_contain':what,'useful':useful})
open(R+'/sources.jsonl','w').write(''.join(json.dumps(r)+'\n' for r in rows))
print(len(rows),sum(1 for e in log if e.get('tool') in('fetch','web search')),[e['url'] for e in log if e.get('blocked')])
