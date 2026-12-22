import json
R='eval/runs/2026-12-22-batch4/metrocog'
F={}
for l in open(R+'/searches.jsonl'):
    e=json.loads(l)
    if e.get('saved'): F[e['saved'].split('/')[-1][:8]]=e
E_=[
('b63fa2c9','board resolution','MetroCOG resolutions, 2019-11-21','yes','p2: Pictometry International Corp. agreement, $90,634.50, MetroCOG $20,000, rest split among towns',False),
('59b03293','board minutes','MetroCOG approved minutes, 2019-11-21','yes','pp2-3: Pictometry flight spring 2020, payments over 3 years; 2015 flight paid by OPM grant',False),
('33180f4a','agenda','MetroCOG agenda, 2019-11-21','partial','p1: Pictometry action item',False),
('6f66094a','committee minutes','GTAC minutes, 2019-12-18','yes','p1: Pictometry contract signed, $20,000 up front; p2: 2013 planimetrics',False),
('131f0b50','board minutes','MetroCOG minutes, 2020-05-28','yes','p4: MetroCOG will cover first year of town share',False),
('e34a7c11','board minutes','MetroCOG draft minutes, 2022-06-30','yes','p4: FY22 funds cover 3rd year of Pictometry; towns not invoiced',False),
('e6c9cc49','board resolution','MetroCOG signed resolutions, 2023-03-30','yes','OCR p1: Pictometry agreement extension, $69,226.92, MetroCOG $23,075.64 (check against page image)',True),
('e6b08910','board minutes','MetroCOG minutes, 2023-03-30','yes','p2: EagleView resolution adopted, flight 2024, towns pay from 2025',False),
('17a6e714','agenda','MetroCOG agenda, 2023-03-30','partial','p1: EagleView action item',False),
('479da541','board minutes','MetroCOG draft minutes, 2026-05-28 (URL slug says 5-28-25)','yes','pp2-3: 2027 EagleView flight, three-year cycle since 2013, adoption to come',False),
('5125cfb1','board minutes','MetroCOG draft minutes, 2026-10-29','partial','p3: cost resolution to be presented at next meeting',False),
('b30ea272','agenda','MetroCOG agenda, 2026-12-22','partial','p1: action item V.b Regional Pictometry Flight; no amount; resolution not yet posted',False),
('8aa522c3','presentation','Proposal For Statewide Planimetrics (MetroCOG GIS director, UConn)','partial','p1: 2013 MetroCOG planimetrics; p10: 2016 state flight buy-ups; no amounts',False),
]
with open(R+'/sources.jsonl','w') as out:
    for k,t,title,u,what,scan in E_:
        e=F[k]; ct='uconn' in e['url']
        out.write(json.dumps({'url':e['url'],'publisher':'UConn CT GIS' if ct else 'MetroCOG','source_type':t,'title':title,'date_found':'2026-12-22','robots_txt':e['robots'],'saved':e['saved'],'text':e.get('text'),'scan':scan,'what_it_seems_to_contain':what,'useful':u})+'\n')
log=[json.loads(l) for l in open(R+'/searches.jsonl')]
print('fetches',sum(x['tool']=='fetch' for x in log),'web',sum(x['tool']=='web search' for x in log),'blocked',sum(bool(x.get('blocked')) for x in log),'failed',[x['url'] for x in log if x['tool']=='fetch' and x.get('status')!=200])
