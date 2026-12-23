import json,os
R='eval/runs/2026-12-23-batch5/boston'
log=[json.loads(l) for l in open(R+'/searches.jsonl')]
def find(u): return next((e for e in log if e.get('url')==u),{})
G='https://gisportal.boston.gov/image/rest/services'
C='City of Boston'
def m(s): return f'{G}/{s}/ImageServer/info/metadata'
rows=[
(f'{G}?f=pjson',C,'GIS server list','City image services','yes','Nearmap layers for 2022, 2023, 2024, 2025 (vertical, true ortho, DSM)'),
(m('NearMap_Vert_Spring_22'),C,'GIS metadata','Nearmap Vertical Photo Map, spring 2022','yes','Nearmap, captures 3/3/2022 to 4/12/2022; no price or buyer'),
(m('vert_geo_nearmap_2022'),C,'GIS metadata','vert_geo_nearmap_2022','yes','Says the imagery was obtained from OEM in 4/2023'),
(m('true_ortho_nearmap_2023'),C,'GIS metadata','Nearmap TrueOrtho 2023','yes','Captures 3/30/2023 to 4/2/2023'),
(m('Vert_Nearmap_Summer_2023'),C,'GIS metadata','Nearmap Vertical Photo Map, summer 2023','yes','Capture 7/11/2023'),
(m('true_ortho_nearmap_2024'),C,'GIS metadata','Nearmap TrueOrtho 2024','yes','Capture 4/10/2024'),
(m('TrueOrtho_Nearmap_2025'),C,'GIS metadata','Nearmap TrueOrtho 2025','yes','Captures 4/10 to 4/14/2025'),
(f'{G}/true_ortho_nearmap_2024/ImageServer?f=pjson',C,'GIS service description','true_ortho_nearmap_2024','partial','0.5 ft pixels, 4 band'),
('http://maps.bostonplans.org/3d/3D_Data_Documentation.pdf','Boston Planning Department','data documentation','3D Data Documentation','yes','PDF page 11: Nearmap oblique links need a Nearmap login; PDF page 18: 2023 ortho tiles, source Nearmap 2023'),
('https://www.cityofboston.gov/MAPS/initiatives.asp',C,'web page','Enterprise GIS initiatives','partial','Spring 2011 flight and planimetric layers (before 2016, no vendor or amount)'),
('https://www.boston.gov/node/16500786',C,'bid notice','Spatially referenced street level imagery, EV00016801 (2026)','no','Street level imagery, excluded'),
('https://boston.gov/departments/parks-and-recreation/canopy-change-assessment',C,'web page','Canopy Change Assessment','partial','Lidar and satellite imagery used for 2019 to 2024 canopy assessment; no purchase'),
('https://www.boston.gov/sites/default/files/file/2026/03/Canopy%20Assessment%20Report%20-2019-2024%20version%202-23-26_2.pdf',C,'report','Canopy Assessment Report 2019-2024','partial','Lidar and imagery method; lidar is tracked separately; no price'),
('https://boston.gov/departments/new-urban-mechanics/treetect',C,'web page','TreeTect','no','Satellite imagery tree detection prototype'),
('https://www.boston.gov/node/16575791',C,'public notice','Metro Boston Homeland Security Region meeting, April 2026','no','No imagery mention'),
('https://www.bostonplans.org/getattachment/65dba1c1-0947-4dac-9309-23b395849bb0','BPDA','document','attachment from capital plan search','no','Project submission requirements'),
('https://gis.boston.gov/arcgis/rest/services?f=pjson',C,'GIS server list','ArcGIS folders','no','No vendor named'),
('https://www.boston.gov/departments/innovation-and-technology',C,'web page','DoIT','no',''),
]
with open(R+'/sources.jsonl','w') as f:
    for u,p,t,title,useful,what in rows:
        e=find(u); assert e.get('saved'),u
        f.write(json.dumps({'url':u,'publisher':p,'source_type':t,'title':title,'date_found':'2026-12-23','robots_txt':e.get('robots'),'saved':e['saved'],'text':e.get('text'),'scan':False,'what_it_seems_to_contain':what,'useful':useful})+'\n')
    blocked=[('https://data.boston.gov/api/3/action/package_search?q=checkbook','robots.txt disallows /api/'),('https://data.boston.gov/dataset/checkbook-explorer','server returned 403'),('https://www.mass.gov/info-details/massgis-data-2025-aerial-imagery','robots.txt returned 403'),('https://www.bwsc.org/builders-contractors/general-information/property-research','robots.txt could not be read (TLS error)')]
    for u,w in blocked:
        f.write(json.dumps({'url':u,'date_found':'2026-12-23','robots_txt':w,'saved':None,'text':None,'what_it_seems_to_contain':'not read: '+w,'useful':'no'})+'\n')
    print(len(rows))
