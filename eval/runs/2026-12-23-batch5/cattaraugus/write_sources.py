import json,os
R='eval/runs/2026-12-23-batch5/cattaraugus'
key={
'767f3a6d2223065b':('minutes','Legislature minutes, February 25, 2026','yes','Act 94-2026 adopted: Pictometry/EagleView, nine years 2026-2034, not to exceed $368,010 (PDF p19)'),
'19149b3f4e432de3':('prefile','Prefile, February 18, 2026','partial','Act 94-2026 proposed text (PDF pp2, 27); adoption is in the Feb 25 minutes'),
'146a014c7c2e26a5':('minutes','Legislature minutes, November 13, 2019','yes','Act 480-2019 adopted: amended Pictometry license, $35,465.66/yr, $106,396.98 over 3 years; cites Act 223-2012 (PDF p17)'),
'5167d688dfa57f44':('prefile','Prefile, November 6, 2019','partial','Act 480-19 proposed text (PDF pp3, 26)'),
'cffe9386f3cab4e4':('minutes','Legislature minutes, December 13, 2017','yes','Act 585-2017 adopted: Pictometry software support, $2,950, calendar 2018 (PDF p18)'),
'02fae397d5de3e02':('minutes','Legislature minutes, October 10, 2018','yes','Act 445-2018 adopted: Pictometry software support, $2,950, calendar 2019 (PDF p12)'),
'013a33e775264d44':('minutes','Legislature minutes, November 9, 2016','yes','Act 500-2016 adopted: Pictometry software support, $2,500, calendar 2017; cites Act 512-2015 (PDF pp8-9)'),
'a86a701fe457dc8b':('prefile','Prefile, October 3, 2018','partial','Act 445-2018 proposed text (PDF pp2, 22)'),
}
seen=set()
with open(R+'/sources.jsonl','w') as out:
    for l in open(R+'/searches.jsonl'):
        e=json.loads(l)
        if e.get('tool')!='fetch' or not e.get('saved') or e['url'] in seen: continue
        seen.add(e['url'])
        k=e.get('sha256_16')
        t,title,u,what=key.get(k,('web page' if e['saved'].endswith('.html') else 'legislature document', e['url'].rsplit('/',1)[-1],'no','No imagery purchase found' ))
        if e['saved'].endswith('.html') and ('resolutions' in e['url'] or 'archive' in e['url']): u,what='partial','Index of minutes, agenda and prefile links'
        out.write(json.dumps({'url':e['url'],'publisher':'Cattaraugus County','source_type':t,'title':title,'date_found':'2026-12-23','robots_txt':e.get('robots'),'saved':e['saved'],'text':e.get('text'),'scan':bool(e.get('scan')),'what_it_seems_to_contain':what,'useful':u})+'\n')
