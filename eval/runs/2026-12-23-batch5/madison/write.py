import json,os
R='eval/runs/2026-12-23-batch5/madison'
url={}
for l in open(R+'/searches.jsonl'):
    e=json.loads(l)
    if e.get('saved'): url[os.path.basename(e['saved'])[:16]]=e
rows=[
('12e2d89fb7ff7f93','minutes','Supervisors Notebook February 2018','p4: Planning Committee on the current Pictometry agreement (good through 2021), 2018 flight and resolution upgrade for an added amount','yes'),
('1e0605204abfcadb','budget','2027 Adopted Budget','p244: Planning PICTOMETRY line, 2025 actual to 2027 adopted','yes'),
('46c3bfcc8a02d56f','budget','2027 Tentative Budget','p243: same PICTOMETRY line before adoption','partial'),
('b9009bf2d66c357d','budget','2024 Adopted Budget','p358: A802080 540128 Pictometry, 2022 actual to 2024 adopted','yes'),
('b7d711173bc95147','budget','2022 Adopted Budget','p163: Pictometry lines, 2020 actual to 2022 adopted','yes'),
('f491e7b124512a70','budget','2019 Adopted Budget','p162: Pictometry line, 2017 actual to 2019 adopted','yes'),
('e0f4efb7240f0205','budget','2016 Adopted Budget','no Pictometry/imagery term found','no'),
('3b65e281447b8593','minutes','Board of Supervisors May 12, 2020','p7: budget transfer of the Pictometry amount between account codes','partial'),
('f212e193464ed2b6','agenda','Board of Supervisors May 12, 2020 packet','p12: same transfer','partial'),
('2f2f95808094da07','minutes','Board of Supervisors February 11, 2020','p13: Res. 20-34, FutureView conference; cites existing contract pricing plan','partial'),
('d23f55877fbccf1b','agenda','Board of Supervisors February 11, 2020 packet','p16: same resolution, draft','partial'),
('3a74c65028de4d04','agenda','Finance, Ways and Means May 2, 2019 packet','p8: SDG ImageMate upgrade including Pictometry log-in; software, not imagery purchase','partial'),
('90513a4ccfca2c8d','minutes','Board of Supervisors February 13, 2018','p6: Res. 18-16, GovPilot software using Pictometry data; software, not imagery','partial'),
('f0f781847ebed81b','minutes','Supervisors Notebook November 2018','p11: Pictometry named in Planning budget review; no amount for it seen in the passage','partial'),
('cdb8d13116d716bc','minutes','Planning Committee August 30, 2018','p3: same passage','partial'),
('4ba1e4c741a778cd','web page','Prices for Map Copies & GIS Data','county sells Pictometry image maps; not a purchase','no'),
]
with open(R+'/sources.jsonl','w') as f:
    for h,t,title,what,u in rows:
        e=url[h]
        f.write(json.dumps({'url':e['url'],'publisher':'Madison County, NY','source_type':t,'title':title,'date_found':'2026-12-23','robots_txt':e['robots'],'saved':e['saved'],'text':e.get('text'),'scan':bool(e.get('scan')),'what_it_seems_to_contain':what,'useful':u})+'\n')
    for u,t,title,what in [('https://madisoncony.api.civicclerk.com/v1/Events','records system','CivicClerk, agendas and minutes 2021 on','blocked'),('https://www.madisoncounty.ny.gov/bids.aspx','bids','Bids page','blocked')]:
        f.write(json.dumps({'url':u,'publisher':'Madison County, NY','source_type':t,'title':title,'date_found':'2026-12-23','robots_txt':'disallows Claude agents','saved':None,'text':None,'scan':False,'what_it_seems_to_contain':what,'useful':'no'})+'\n')
