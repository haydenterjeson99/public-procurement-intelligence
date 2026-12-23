import csv
p='data/verified/reference.yaml'; s=open(p).read()
def sub(a,b):
    global s; assert s.count(a)==1,(a,s.count(a)); s=s.replace(a,b)
sub('\naliases:\n','''  - {id: org-bergen-county-nj, name: Bergen County (New Jersey), kind: local_government, jurisdiction: nj-county-bergen}
  - {id: org-monmouth-county-nj, name: Monmouth County (New Jersey), kind: local_government, jurisdiction: nj-county-monmouth}
  - {id: org-ocean-county-nj, name: Ocean County (New Jersey), kind: local_government, jurisdiction: nj-county-ocean}
  - {id: org-nj-dep, name: New Jersey Department of Environmental Protection, kind: state_agency, jurisdiction: nj-state}
  - {id: org-nj-oit, name: "New Jersey Office of Information Technology (Office of GIS)", kind: state_agency, jurisdiction: nj-state}
  - {id: org-dell-marketing, name: "Dell Marketing, LP", kind: vendor, notes: "Reseller; named in Ocean County's 2016 agenda for Pictometry software"}
  - {id: org-orleans-county, name: Orleans County, kind: local_government, jurisdiction: ny-county-orleans}
  - {id: org-oswego-county, name: Oswego County, kind: local_government, jurisdiction: ny-county-oswego}
  - {id: org-city-of-springfield-ma, name: City of Springfield (Massachusetts), kind: local_government, jurisdiction: ma-city-springfield}

aliases:
''')
i=s.index('  - {jurisdiction: ny-county-oswego'); j=s.index('\n',i); s=s[:i]+'''  - {jurisdiction: ny-county-oswego, source_type: "resolutions, capital plan and budget", date_from: 2018-01-01, date_to: 2026-12-23, last_success: 2026-12-23, status: partial, gaps: "Batch 6: reopened after a bug in the fetch tool was fixed; the 2022 project found; the Pictometry contract, payments and other flight years not found"}'''+s[j:]
i=s.index('  - {jurisdiction: ny-county-orleans'); j=s.index('\n',i); s=s[:i]+'''  - {jurisdiction: ny-county-orleans, source_type: "budgets and legislature minutes", date_from: 2018-01-01, date_to: 2026-12-23, last_success: 2026-12-23, status: partial, gaps: "Batch 6: reopened after a bug in the fetch tool was fixed; budgets for 2018 to 2027 and 15 sets of minutes read; 2016 to 2020 minutes not found"}'''+s[j:]
C=[("nj-county-bergen","board resolutions (Legistar titles)","2016-01-01","partial","Batch 6: found by title; bill lists, budgets and the capital ordinance behind the account not read"),
("nj-county-monmouth","town resolutions and web search","2016-01-01","partial","Batch 6: the county's records search needs a form, which was not submitted; county resolutions and prices not found"),
("nj-county-monmouth","county website (monmouthcountynj.gov)",None,"blocked","The site refuses AI tools"),
("nj-county-ocean","board agendas and 2026 budget","2016-01-01","partial","Batch 6: 15 sampled agendas and the 2026 budget read; minutes and most agendas not read"),
("nj-state","mapping forum minutes, news pages and payment totals","2015-01-01","partial","Batch 6: no price or award found; the yearly payment totals show no imagery company paid for a statewide flight"),
("ny-county-clinton","resolutions and budgets","2017-01-01","partial","Batch 6: 2018 to 2023 resolution books and four budgets read, no purchase found; 2016 and 2017 resolutions and most 2024 to 2026 meetings not read"),
("ny-county-otsego","budgets and board minutes","2018-01-01","partial","Batch 6: 2018 to 2023 budgets and 19 sets of minutes read, no purchase found; 2024 to 2027 budgets and most minutes not read"),
("ny-county-herkimer","legislature minutes and 2025 budget","2016-01-01","partial","Batch 6: no purchase found from 2016 on; most sessions not read"),
("ny-county-montgomery","resolution list and budgets","2016-01-01","partial","Batch 6: the resolution list names a 2018 Pictometry contract, no amount; the 2026 budget is a scan not read"),
("ny-county-montgomery","resolution text pages",None,"blocked","The site refuses automated reading of these pages"),
("ny-county-delaware","web search and town minutes","2012-01-01","partial","Batch 6: only records from 2012 found"),
("ny-county-delaware","county website (delcony.gov)",None,"blocked","The site refuses AI tools"),
("ma-city-worcester","city operating and capital budgets","2020-07-01","partial","Batch 6: the fiscal 2026 budget names Nearmap software with no amount; payments not read"),
("ma-city-worcester","council records and checkbook data",None,"blocked","The meeting portal and the data host refuse AI tools"),
("ma-city-springfield","yearly payment files and budgets","2017-07-01","partial","Batch 6: payment files for fiscal 2018 to 2026 searched by company name; contracts not found"),
("ma-city-quincy","city budgets and web search","2017-07-01","partial","Batch 6: fiscal 2018 to 2027 budgets searched, no purchase found; most of the 2022 budget is a scan not read")]
lines=s.rstrip('\n').split('\n')
k=max(n for n,l in enumerate(lines) if l.startswith('  - {jurisdiction:') and 'last_success' in l)
new=[]
for jid,t,a,st,g in C:
    d=f"date_from: {a}, date_to: 2026-12-23, " if a else ""
    new.append(f'  - {{jurisdiction: {jid}, source_type: "{t}", {d}last_success: 2026-12-23, status: {st}, gaps: "{g}"}}')
lines[k+1:k+1]=new; i=[n for n,l in enumerate(lines) if '{id: ny-state' in l][0]; lines.insert(i+1,'  - {id: nj-state, name: State of New Jersey, kind: state}')
open(p,'w').write('\n'.join(lines)+'\n')
L='registry/leads.csv'; r=list(csv.DictReader(open(L,newline=''))); c=list(r[0])
for x in r:
    if x['lead_id']=='L-033': x['question']="What contract was behind Oswego County's 2022 and 2023 Pictometry photos, what was paid, and is there a flight after 2023?"; x['why_it_matters']="The county set aside $131000 in 2022 while already under contract; the 2026 budget still names Pictometry software"; x['next_source']="Legislature resolutions from 2018 to 2021 and 2024 on"
A=[("Bergen County, New Jersey","What has Bergen County paid Nearmap, and was the subscription renewed in late 2026?","Approvals come every autumn; the last found is November 2025","Bill lists for vendor 26071 and the 2026 resolutions on Legistar","nj"),
("Monmouth County, New Jersey","What does Monmouth County pay Nearmap, and did the $250000 grant come through?","A web search result names a five-year Nearmap license of $686329 through SHI from 2026; no official record was read","The county's public records search (OPRS) and May and June 2026 commissioners' minutes, read by a person in a browser","nj"),
("Ocean County, New Jersey","What does Ocean County pay for Pictometry and Nearmap?","A 2016 agenda names Pictometry through Dell; a February 2026 state list names Ocean as a Nearmap user","Minutes of March 2 2016 and Tax Board lines in the budgets","nj"),
("State of New Jersey","What did the 2020 and 2025 statewide flights cost, and which agencies paid?","State agencies pool money and the US Geological Survey hires the company, so state award lists do not show it","Geological Survey contract records for New Jersey; mapping forum minutes for 2023 and 2024","nj"),
("Orleans County","How is the $39140 a year split among Orleans County's towns, when are the three flights, and what did the earlier program cost?","The first flight under the nine-year agreement has not been dated","Town board minutes from early 2026; finance committee minutes from January 2026","ny"),
("City of Springfield","What contract is behind Springfield's Nearmap payments, and did $7640 to Sanborn and $40450 to WSP USA in fiscal 2021 pay for aerial photos?","The Sanborn and WSP rows are charged to an account named GIS20 and the city has a 2020 photo layer; the rows do not say what was bought","Capital orders behind accounts GIS20 and GIS25; the fiscal 2027 payment file","ma"),
("Montgomery County","What did Montgomery County's 2018 Pictometry contract (Resolution 31 of 2018) cost, and was it renewed?","The resolution list gives only the title","The resolution text, read by a person in a browser; the scanned 2026 budget","ny"),
("City of Worcester","What does Worcester pay Nearmap, and who won its 2021 aerial imaging bid?","The fiscal 2026 budget names Nearmap software with no amount; a web search result names a $27250 item in December 2026","Open Checkbook files and the December 1 2026 council journal, read by a person in a browser","ma"),
("State of New Jersey","Which New Jersey counties buy EagleView or Nearmap?","A February 2026 county coordinators' list names Atlantic and Monmouth for EagleView and Burlington, Ocean, Morris and Warren for Nearmap","Commissioners' resolutions of Burlington and Atlantic counties","nj")]
n=48
for a in A:
    r.append(dict(zip(c,[f"L-0{n}","2026-12-23",a[0],a[1],a[2],a[3],"no","open",a[4]]))); n+=1
w=csv.DictWriter(open(L,'w',newline=''),c,lineterminator='\n'); w.writeheader(); w.writerows(r)
Q='registry/queue.csv'; raw=open(Q,newline='').read(); eol='\r\n' if '\r\n' in raw else '\n'
r=list(csv.reader(raw.splitlines()))
done={'Clinton County','Otsego County','Herkimer County','Montgomery County','Delaware County','Orleans County','Oswego County'}
for x in r[1:]:
    if x[0] in done: done.discard(x[0]); x[-2:]=['done','2026-12-23-batch6']
for d in sorted(done): r.append([d,'6','No imagery agreement in Open Book','allowed (2026-12-23)','done','2026-12-23-batch6'])
csv.writer(open(Q,'w',newline=''),lineterminator=eol).writerows(r)
