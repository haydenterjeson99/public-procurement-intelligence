import json,os
R='eval/runs/2026-12-23-batch5/cambridge'
log=[json.loads(l) for l in open(R+'/searches.jsonl')]
def rec(sub,pub,typ,title,what,useful):
    e=[x for x in log if x.get('tool')=='fetch' and sub in x.get('url','') and x.get('saved')][-1]
    return dict(url=e['url'],publisher=pub,source_type=typ,title=title,date_found='2026-12-23',robots_txt=e['robots'],saved=e['saved'],text=e.get('text'),scan=e.get('scan',False),what_it_seems_to_contain=what,useful=useful)
C='City of Cambridge';O='City of Cambridge open data'
rows=[
rec('sectionvipublicinvestment',C,'adopted capital budget','FY26 Adopted Budget, Section VI Public Investment','PDF p.15 (printed VI-14): GIS Flyover project for spring 2026, FY26 appropriation from Free Cash; also listed on PDF pp.8 and 11','yes'),
rec('contract_id+in',O,'contract register','Contracts bid list: NV5 and Nearmap rows','NV5 COC-RFP-FY26-30780 photogrammetry and GIS base map (2026-03-18 to 2027-03-17); Insight COC-CO-FY27-31156 Nearmap vertical imaging, state contract (2026-08-29 to 2027-08-29). No amounts','yes'),
rec("9chi-2ed3.json?$q=flyover",O,'capital budget data','Budget - Capital: GIS Flyover','FY2026 Finance GIS Flyover approved amount row','yes'),
rec("iud6-avxc.json?$q=GIS",O,'historical bid list','Bid List (Historical): GIS','RFP 7910, photogrammetry, GIS base map and lidar (released 2018-01-25); 2010 RFP 5141 (before range). No vendor or amount','yes'),
rec('upper(bid_title)',O,'historical bid list','Bid List (Historical): lidar and 3D','Informal bids 8760 and 11611 LiDAR Data Acquisition (track separately); 6631 3D models. No dates, vendor or amount','partial'),
rec('Cambridge2018',C,'GIS metadata','2018 Cambridge Orthophoto','Flown 2018-04-22 by Keystone Aerial Surveys for WSP USA; no cost','partial'),
rec('Cambridge2021',C,'GIS metadata','2021 Cambridge Orthophoto','Flown spring 2021 by Quantum Spatial for the city; no cost or contract','partial'),
rec('orthojpg',C,'GIS data page','3D data orthophoto tiles','Credits a spring 2025 Nearmap flight; no cost','partial'),
rec('fy18submittedbudget',C,'submitted budget','FY18 Submitted Budget','No flyover, orthophoto or planimetric match in text','no'),
rec('fy21adoptedbudget.pdf',C,'adopted budget','FY21 Adopted Budget','No flyover, orthophoto or planimetric match in text','no'),
]
open(R+'/sources.jsonl','w').write(''.join(json.dumps(r)+'\n' for r in rows))
