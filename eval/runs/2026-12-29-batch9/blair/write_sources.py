import json
R='eval/runs/2026-12-29-batch9/blair'
def row(u,t,title,h,what,useful,scan=False):
    ext='.html' if t=='web page' else '.pdf'
    return dict(url=u,publisher='Blair County, PA',source_type=t,title=title,date_found='2026-12-29',robots_txt='allowed',
        saved=f'{R}/raw/{h}{ext}',text=None if ext=='.html' else f'{R}/raw/{h}.pdf.txt',scan=scan,what_it_seems_to_contain=what,useful=useful)
B='https://www.blaircountypa.gov/getmedia/'
M='minutes (agenda and minutes in one file)'
rows=[
row(B+'9916543b-9866-49c9-a47f-bbd61d10db4c/20180724WorkSessionMinutes.pdf',M,'Work Session, July 24, 2018','1753686fff3ee4f9','PDF p.3 and p.7: Resolution 272-2018 adopted; amends 2013 Pictometry agreement, $2,200 applied to Connect extension 2017-09-19 to 2018-09-19','yes'),
row(B+'a1e881a4-0cd4-4f71-bf12-2a4bd1b74e9f/20180911WorkSessionMinutes.pdf',M,'Work Session, September 11, 2018','62c2281af64ea1e0','PDF p.2 and p.11: Resolution 331-2018 adopted; Pictometry Connect 50 seats, $2,200, 2018-09-19 to 2019-09-19, reimbursable from PEMA grant funds','yes'),
row(B+'2888c71a-3885-4731-bf8e-d7d3c2ecb07f/20200811WorkSessionMinutes.pdf',M,'Work Session, August 11, 2020','9b6e2ec726c52a5d','PDF p.3, p.7, p.12: Resolution 324-2020 adopted; Connect extension 2020-09-19 to 2021-09-19, $2,200','yes'),
row(B+'b09b59d6-0e86-4cf0-bed7-091ffaa9218e/20210907WorkSessionAgenda-rev.pdf','agenda','Work Session Agenda, September 7, 2021','72ba68d5ef129b16','PDF p.2: proposed Pictometry agreement, up to three collections at $127,099.00 each','yes'),
row(B+'5773dd23-81d9-4360-b225-89ceff0a1df1/20210909BusinessSessionAgenda.pdf','agenda','Business Session Agenda, September 9, 2021','8242a5a631505bd7','PDF p.2: Resolution 375-2021 approving the agreement (agenda, vote not shown)','yes'),
row(B+'c022dc89-bff7-4a6f-9bfc-ebe2228341df/20231017-Meeting-Minutes.pdf','minutes','Work Session, October 17, 2023','a91735b1ae4db72f','PDF p.4: request to approve 2024 Lift Letter, contract #C2490948, $127,099.00, ARPA','yes'),
row(B+'d71763fd-9c7c-450b-a12f-8fbad21076e5/20231019-Meeting-Minutes.pdf','minutes','Business Session, October 19, 2023','b9b3691759af8791','PDF p.1: Resolution 499-2023 adopted; second of three collections, $127,099.00, ARPA eligible','yes'),
row(B+'558d39e3-30fe-4600-8b04-506ae0ed9bfd/20201222WorkSessionMinutes.pdf',M,'Work Session, December 22, 2020','d6027d50ff1b5dba','No Pictometry or EagleView in the text layer','no'),
row(B+'881699ca-847a-4068-9f09-48e4c6909f88/20201027WorkSessionMeetingMinutes.pdf',M,'Work Session, October 27, 2020','4e7b0028419f678c','No Pictometry or EagleView','no'),
row(B+'6826daf7-ebc3-4df9-b854-384d1afe4568/20201208WorkSessionMinutes.pdf',M,'Work Session, December 8, 2020','b6d940154b1955cc','GIS item is Esri licences only','no'),
]
for u,h,d in [('754edd2a-95f2-4221-b346-1558de007329/20210810WorkSessionAgenda','dd2eb1163dcf2c6a','August 10, 2021'),('87051ad9-9f20-4d11-95c5-373e8ffa8fd1/20210817WorkSessionAgenda','50ea1b78fb3cb15c','August 17, 2021'),('608b3983-62d0-43e4-8373-c6da683e0c85/20210812BusinessSessionAgenda','99bae08f10dcca24','August 12, 2021'),('21889f33-dfec-48ec-bc8a-a139eaf6abfe/20210824WorkSessionAgenda-rev','0d2bb22a3a729828','August 24, 2021'),('cc386808-d750-41bb-85c3-bbcdf572f583/20210727WorkSessionAgenda','526fcacacb7602e0','July 27, 2021'),('73449498-9832-495a-8ba4-2a680767c67d/20210831WorkSessionAgenda-rev','38a27ff64d215720','August 31, 2021'),('4ea69737-c57f-4bb5-8d16-ffc45fa95ce9/20210720WorkSessionAgenda','c72ccd7875cbae9f','July 20, 2021'),('77e9e09c-b1a9-4b5f-8299-3044adc6947d/20210914WorkSessionAgenda','a43824457255de2d','September 14, 2021')]:
    rows.append(row(B+u+'.pdf','agenda','Agenda, '+d,h,'No Pictometry or EagleView','no'))
for u,h,d in [('9f6aa82d-b512-4c10-805f-5038121a2778/20261210','e4af00ab3267c090','December 10, 2026'),('0df60c0d-61fb-42e4-836b-21f0d7c3dcaf/20261119','5b43e456678f013a','November 19, 2026'),('628e50f2-732e-44c9-956c-e359cf6ef244/20261029','6f7a9558b88c0d24','October 29, 2026'),('f9f86b21-f29d-4b05-aeca-f6d50d7ff640/20261203','169df0fceed81219','December 3, 2026'),('3d09ec2b-2293-460a-a5bb-bd988f45fa06/20261015','7b3e39b226404661','October 15, 2026')]:
    rows.append(row(B+u+'-Meeting-Minutes.pdf','minutes','Meeting Minutes, '+d,h,'Scan read by OCR; no Pictometry, EagleView or lift letter found','no',True))
S='https://www.blaircountypa.gov/'
for p,h,w,uf in [('sitemap.xml','b951f9f980251cbc','site map; lists yearly commissioners minutes pages','partial'),('departments/meetings-minutes','981e10a0c6dce37a','2018 and older meeting files','partial'),('departments/finance/budget-reports','b96ab35d5a17fce2','links to budget summaries and adopted budgets 2020 to 2027 (not opened)','partial'),('departments/commissioners/2021-commissioners-minutes','f6a5e85623f415c5','2021 agendas, and minutes through July 1','yes'),('departments/commissioners/2022-commissioners-minutes','0dd3cf88ad401c3a','2022 meeting files (not opened)','partial'),('departments/commissioners/2025commissionersminutes','c63b5f18ff27385b','2025 meeting files (not opened)','partial'),('departments/commissioners/2026commissionersminutes','149b6e375e48128d','2026 meeting files','yes')]:
    r=row(S+p,'web page',p,h,w,uf)
    if p=='sitemap.xml': r['saved']=f'{R}/raw/{h}.xml'
    rows.append(r)
open(R+'/sources.jsonl','w').write(''.join(json.dumps(r)+'\n' for r in rows))
import os
print(len(rows),[r['saved'] for r in rows if not os.path.exists(r['saved'])])
