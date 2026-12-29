import re,json,html,sys
for l in open('eval/runs/2026-12-29-batch10/hudson/searches.jsonl'):
    d=json.loads(l)
    if 'meeting-dates' in d.get('url','') and d.get('saved'):
        y=re.search(r'/(\d{4})-meeting',d['url']).group(1)
        if y not in sys.argv[1:]: continue
        seen=set()
        for u,t in re.findall(r'<a[^>]+href="([^"]+)"[^>]*>(.*?)</a>',open(d['saved']).read(),re.S):
            t=html.unescape(re.sub(r'<[^>]+>|\s+',' ',t)).strip()
            if re.search(r'(April|March|0[34]-)',t+u.rsplit('/',1)[-1]) and u not in seen and 'Caucus' not in u:
                seen.add(u); print(t,'|',u.split('sites/14/')[-1])
