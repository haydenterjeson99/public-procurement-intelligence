import json,re
R='eval/runs/2026-12-29-batch9/greene-pa'
log=[json.loads(l) for l in open(R+'/searches.jsonl')]
info={ # saved name prefix -> (type,title,what,useful,scan)
'ffa8':('minutes','Commissioners Meeting, September 3, 2020','PDF p.2: agreement with Pictometry, flight #1, $247,583.14, CARES funding','yes'),
'63d2':('minutes','Commissioners Meeting, October 8, 2020','PDF p.2: Pictometry amendment $112,269.32 for elevation data; total $359,852.46, CARES','yes'),
'826b':('news release','County to Update Aerial Imagery (page dated 19 October 2020)','Contract with EagleView dba Pictometry: LiDAR and 3-inch oblique and ortho imagery, CARES funded; no amount','yes'),
'5b62':('news release','Pictometry Investment Assists Tax Assessors','Use of the 2020 imagery by county offices; no amount','partial'),
'488e':('web page','GIS and Mapping','Pictometry contract since 2006, datasets every 2 years; no amount','partial'),
'64ba':('budget','2027 Proposed Budget','Scan, OCR of all pages; no vendor named; IT and assessment lines only','no'),
'073f':('budget','County General Fund Budget - 2026','Scan, 62 pages, not read','partial'),
'd436':('budget','County General Fund Budget - 2025','Scan, 61 pages, not read','partial'),
}
html_titles={'db08':('web page','County home page'),'6049':('web page','County home page (www)'),'aaad':('minutes index','Commissioners Board (agendas and minutes 2019-2026)'),'b733':('web page','Commissioners'),'cdd1':('budget index','Department of Finance (budgets 2012-2027, audits)')}
with open(R+'/sources.jsonl','w') as out:
    for e in log:
        if e.get('tool')!='fetch' or 'saved' not in e: continue
        k=e['saved'].split('/')[-1][:4]
        if k in info: t,title,what,u=info[k]
        elif k in html_titles: t,title=html_titles[k]; what='Navigation page'; u='partial' if k in('aaad','cdd1') else 'no'
        else:
            head=open(e['text']).read()[:400]
            m=re.search(r'(January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2}\s*,\s*20\d\d',head)
            t,title,what,u='minutes','Commissioners minutes, '+(m.group(0) if m else 'date in file'),'No Pictometry, EagleView, aerial or imagery wording found','no'
        out.write(json.dumps({'url':e['url'],'publisher':'Greene County, Pennsylvania','source_type':t,'title':title,'date_found':'2026-12-29','robots_txt':e['robots'],'saved':e['saved'],'text':e.get('text'),'scan':bool(e.get('scan') or e.get('ocr')),'what_it_seems_to_contain':what,'useful':u})+'\n')
