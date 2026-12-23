import json
R='eval/runs/2026-12-23-batch5/livingston'
rows=[]
years={'1175':2024,'1012':2023,'1004':2022,'1001':2021,'982':2020,'882':2019,'814':2018,'815':2017,'816':2016}
for l in open(R+'/searches.jsonl'):
    e=json.loads(l)
    if e.get('tool')!='fetch' or 'saved' not in e: continue
    u=e['url']; last=u.rsplit('/',1)[-1]
    typ,title,what,useful='web page',last,'site navigation','no'
    if 'ViewFile/Item/' in u:
        typ,title,what='journal of proceedings',f"{years[last]} Journal of Proceedings",'annual board proceedings; no imagery vocabulary match' + (' (only "Ortho-McNeil", PDF p176, a drug maker)' if last=='1001' else '')
    elif '/Minutes/' in u:
        typ,title='minutes',f'Minutes {last}'
        what='agenda search hit; no imagery purchase'
        if '03062024' in u: what,useful='PDF p13: GIS report that New York State flew Livingston County in April 2023 (DOQQ program); no county purchase or cost','partial'
    elif '/Search/' in u: typ,title,what,useful='search results',u.split('term=')[1].split('&')[0],'Agenda Center search','partial'
    elif 'AMID=68' in u: typ,title,what,useful='document list','Journal of Proceedings list','links to annual journals','yes'
    elif u.endswith('AgendaCenter'): typ,title,what,useful='document list','Agenda Center','agendas and minutes','partial'
    rows.append(dict(url=u,publisher='Livingston County, NY',source_type=typ,title=title,date_found=e['at'][:10],robots_txt=e['robots'],saved=e['saved'],text=e.get('text'),scan=bool(e.get('scan')),what_it_seems_to_contain=what,useful=useful))
open(R+'/sources.jsonl','w').write(''.join(json.dumps(r)+'\n' for r in rows))
log=[json.loads(l) for l in open(R+'/searches.jsonl')]
n=lambda f:sum(map(f,log))
counts=(n(lambda e:e.get('tool')=='fetch'),n(lambda e:e.get('tool')=='web search'),n(lambda e:bool(e.get('blocked'))),len(rows))
open(R+'/summary.md','w').write(f'''# Livingston County discovery, 2026-12-23

## Counts
{counts[0]} fetches, {counts[1]} web searches logged, {counts[2]} blocked, {counts[3]} sources in sources.jsonl.

## Yield
No county imagery purchase, approval, bid or amount found.

- Open Book ITS revenue contracts snapshot (2026-12-06): no Livingston row.
- Agenda Center search, 2016 to 2026: no results for orthoimagery, Pictometry or EagleView.
- Journals of Proceedings 2016 to 2024: no imagery hits. The only "ortho" match is Ortho-McNeil (2021 journal, PDF p176).
- One related record: 2024-03-06 minutes, PDF p13 (raw/f1e38e1bcd27cc38.pdf). GIS report says New York State flew the county in April 2023. State program flight, no county cost.

This does not show the county bought no imagery. Small purchases may not reach the board.

## Blocked
Nothing.

## Not checked
- 2025 journal: not listed in the Archive Center when fetched.
- 2025 and 2026 minutes: only a few agenda search hits opened; several "aerial" hits from 2026 not read.
- Adopted budgets 2016 to 2027 (IT/GIS and Real Property Tax lines).

## Best next sources
1. Adopted budgets, https://www.livingstoncountyny.gov/AgendaCenter (links to /DocumentCenter/View/, e.g. 24799 for 2027).
2. 2025 and 2026 Board of Supervisors minutes in the Agenda Center.
3. County GIS portal and orthoimagery pages (https://gis.livingstoncountyny.gov/portal/home/index.html; https://gis.ny.gov/livingston-county-orthoimagery-downloads) for who paid for county flights.
''')
print(counts)
