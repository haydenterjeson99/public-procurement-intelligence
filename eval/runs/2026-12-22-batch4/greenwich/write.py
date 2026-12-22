import json,os
R='eval/runs/2026-12-22-batch4/greenwich'
log=[json.loads(l) for l in open(R+'/searches.jsonl')]
town='Town of Greenwich'
meta={ # url fragment: publisher, type, title, contents, useful
'View/23352':(town,'capital budget','Final Capital Budget FY2021-22','GIS Map Update lines and cost sheet: aerial photos and planimetrics; PDF pp. 6, 29-30','yes'),
'View/31769':(town,'capital budget','Final Capital Budget FY2022-23','GIS Map Update: spring 2022 fly-over, planimetrics follow-up, cost sheet; pp. 6, 31-32','yes'),
'View/42698':(town,'capital budget','Final Capital Budget FY2024-25','Flyover photos and planimetrics planned for later years; pp. 31-32','yes'),
'Item/351':(town,'capital budget','Final Capital Budget FY2017-18','Adds town planimetrics to 2016 COG-funded aerials; pp. 6, 32','yes'),
'Item/352':(town,'capital budget','Final Capital Budget FY2018-19','GIS Map Update line; p. 6','yes'),
'11285':(town,'capital budget (draft)','First Selectman Capital Budget FY2019-20 draft','GIS Map Update line; p. 6','partial'),
'View/12521':(town,'capital budget','Final Capital Budget FY2019-20','GIS Map Update line; p. 6','yes'),
'_04192022':(town,'BET budget decision day packet','BET Budget Decision Day 2022-04-19','Cuts $20,000 from GIS Map Upgrade; pp. 8, 32','yes'),
'1092?fileID=6747':(town,'BET budget committee packet','BET Budget Committee 2018-05-15','Assessor uses Pictometry software on state flyover; p. 23','partial'),
'_01252022':(town,'BET committee minutes','BET Budget Committee 2022-01-25','No imagery text found','no'),
'Item/159':(town,'operations plan','Operations Plans FY2017-18','2016 aerials and topo funded through regional COG; vendor to add planimetrics; 2013 flyover; pp. 26, 29','yes'),
'38397':(town,'operations plan','Operations Plans FY2023-24','2022 aerial layer delivered; planimetric delivery goal','yes'),
'39350':(town,'operations plan','Operations Plan FY2024-25','2022 planimetrics delivered; p. 22','yes'),
'Item/479':(town,'annual report','Annual Report FY2021-22','2022 aerial layer delivered; base maps 2016, 2022; pp. 43, 123','yes'),
'46499':(town,'annual report','Annual Report FY2023-24','No imagery text found','no'),
'36949':(town,'capital budget','Final Capital Budget FY2023-24','No flyover text found','no'),
'47777':(town,'capital budget','Selectman Capital Budget FY2025-26','No flyover text found','no'),
'48560':(town,'capital budget','Proposed Capital Budget FY2025-26','No flyover text found','no'),
'View/49959':(town,'capital budget','Final Capital Budget FY2025-26','No flyover text found','no'),
'View/56479':(town,'capital budget','Final Capital Budget FY2026-27','No flyover text found','no'),
'56478':(town,'operating budget','Final Budget FY2026-27','GIS staff only','no'),
'460/Budget':(town,'document list','Budget Documents & Schedules','Links to capital budgets; FY2020-21 not linked as a file','partial'),
'westcog.org':('Western Connecticut Council of Governments','web page','WestCOG projects','2014 Kucera flight for southern towns (pre-2016, context); 2016 state flyover','partial'),
'lu31049':('City of Stamford Board of Representatives','vendor proposal','Kucera proposal to Stamford, Nov 2024','Stamford, not Greenwich; mentions earlier regional flights','no'),
'flight2016':('UConn CT ECO','web page','2016 Imagery and Elevation','State flight description','partial'),
'flight2023':('UConn CT ECO','web page','2023 Aerial Imagery and Elevation','State flight description','no'),
}
out=[]
for e in log:
    if e.get('tool')!='fetch' or not e.get('saved'): continue
    for k,v in meta.items():
        if k in e['url']:
            txt=e.get('text')
            out.append(dict(url=e['url'],publisher=v[0],source_type=v[1],title=v[2],date_found='2026-12-22',robots_txt=e.get('robots'),saved=e['saved'],text=txt,scan=bool(e.get('scan')),what_it_seems_to_contain=v[3],useful=v[4]));break
out.append(dict(url='https://www.greenwichct.gov/Bids.aspx',publisher=town,source_type='bid list',title='Bid postings',date_found='2026-12-22',robots_txt='blocked: disallows ClaudeBot, Claude-SearchBot',saved=None,text=None,scan=False,what_it_seems_to_contain='Not read',useful='no'))
open(R+'/sources.jsonl','w').write(''.join(json.dumps(o)+'\n' for o in out))
fetch=[e for e in log if e.get('tool')=='fetch']
c=dict(searches=sum(e.get('tool')=='web search' for e in log),fetches=len(fetch),saved=sum(bool(e.get('saved')) for e in fetch),failed=sum(not e.get('saved') and not e.get('blocked') for e in fetch),blocked=sum(bool(e.get('blocked')) for e in fetch))
u={k:sum(o['useful']==k for o in out) for k in ('yes','partial','no')}
S=f"""# Greenwich, CT discovery, 2026-12-22

Counts: {c['searches']} web searches, {c['fetches']} fetches ({c['saved']} saved, {c['failed']} failed with 404, {c['blocked']} blocked). Sources listed: {len(out)} ({u['yes']} useful, {u['partial']} partial, {u['no']} no). No OCR.

## Found (PDF page numbers; file names are under raw/)

- 2016: aerials and topography funded through the regional council of governments; Town asks to add its own planimetrics. b5a6da3ebcd5e065.pdf pp. 6, 32 (FY2017-18 capital); c3780f9f8de13961.pdf p. 26 (FY2017-18 operations plan, also 2013 flyover p. 29).
- FY2018-19 and FY2019-20 "GIS Map Update" lines: eaba8c064a16843b.pdf p. 6; e561738f229c7b9a.pdf p. 6 (draft); 2ac9ba25d57fcd81.pdf p. 6.
- 2018: Assessor uses Pictometry software with the state flyover (change comparison): 3f67d3564d25b973.pdf p. 23. No purchase record for that software found.
- 2021-2022 flight and planimetrics: 51995c350ea7c82f.pdf pp. 6, 29-30; 3ab58d7bf4fcda36.pdf pp. 6, 31-32 (fly-over in spring 2022, then planimetrics; four-year cycle).
- BET cut of $20,000 to the GIS Map Upgrade, April 2022: 045d1afc2b9771dc.pdf pp. 8, 32.
- Delivery: 42746a5513bdaa51.pdf pp. 43, 123; 81c58bf557f599d8.pdf p. 22; 0f3d1369c8801881.pdf.
- Next cycle: flyover photos and planimetrics planned in later years: e6b5710fd27e8372.pdf pp. 31-32. No flyover text found in the FY2025-26 or FY2026-27 capital budgets, so whether it was funded or moved is unknown.

These are appropriations and plans. No contract, award, vendor or payment for the 2022 work was found. No Nearmap record found.

## Blocked and not found

- /Bids.aspx: robots.txt disallows ClaudeBot and Claude-SearchBot. Not read. AgendaCenter and DocumentCenter are allowed.
- CT ECO 2016 buy-ups page (cteco.uconn.edu/data/flight2016/buyups.htm) returned 404. Search snippets say it lists Greenwich for planimetric buy-up; unverified, not a source.
- FY2020-21 capital budget: listed on the documents page but no file link was extracted.
- Stamford RFP 2025.0186 turns up in searches and is not Greenwich.

## Best next sources

1. BET and Board of Selectmen minutes and packets for 2021-2023 (contract or release for the flight and planimetrics), and BET Budget Committee early 2017 for the $68,000 request.
2. Town purchasing documents under DocumentCenter (RFP or bid tabulation for planimetrics, 2017 and 2022), found by web search for the document URL; a person could also read the bid page.
3. FY2020-21 capital budget and the Comptroller's capital project reports for account 134 GIS Map Update; also CRCOG/CT ECO 2016 and 2023 buy-up lists.
"""
open(R+'/summary.md','w').write(S)
print(c,u,len(out))
