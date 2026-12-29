import json,os
R="eval/runs/2026-12-29-batch10/philadelphia"
def s(url,pub,typ,title,h,ext,what,useful,robots="allowed",text=None):
    p=f"{R}/raw/{h}{ext}"; assert os.path.exists(p),p
    return dict(url=url,publisher=pub,source_type=typ,title=title,date_found="2026-12-29",robots_txt=robots,saved=p,
        text=(p+".txt" if os.path.exists(p+".txt") else None),scan=False,what_it_seems_to_contain=what,useful=useful)
G="https://cityofphiladelphia.github.io/contracts/professional-services/data/"
E="https://philawx.phila.gov/ECONTRACT/Documents/"
C="City of Philadelphia"
rows=[
 s(E+"FrmRenewalList.aspx",C+" (eContract Philly)","contract renewal notices","Renewal list","39c5b3e7e8a2e0bd",".aspx",
   "Pictometry renewals: 2020422-03 (2022-12-31 to 2023-12-30, $158,295); 2420379-01 ($693,676, 2024-12-31 to 2025-12-30), -02 and -03 ($133,650 each, to 2027-12-30). Listed renewal amounts, not payments.","yes"),
 s(E+"FrmAwardList.aspx",C+" (eContract Philly)","notices of intent to contract","Award list","0e3e368de04ce1b6",".aspx",
   "Entry 21230804131123, OIT, dated 02/23/2024: RFP for oblique and orthogonal imagery of the whole city. Vendor name is on the executed list.","yes"),
 s(E+"FrmExecutedList.aspx",C+" (eContract Philly)","executed contract list","Executed contracts","161cf5314bb8d42c",".aspx",
   "21230804131123, Pictometry International Corp., OIT, 12/31/2023 to 12/30/2024. No amount.","yes"),
 s(E+"FrmAmendmentList.aspx",C+" (eContract Philly)","amendment list","Amendment list","9b9611ee6dfc5085",".aspx",
   "Only Pictometry row is 0820483-03 (2011-02-11 to 2012-02-10), before 2016.","no"),
 s(G+"FY-2016-Q4.csv",C,"professional services contract report","FY2016 Q4","aef26e4c6f5537da",".csv",
   "1220457 item 122045704, Digital Orthographic Imag, 2/29/2016-8/28/2016, amount 0, total payments 480,720.89; 1620423, Digital Aerial Imagery, 2/29/2016-2/28/2017, amount 81,715.","yes"),
 s(G+"FY-2017-Q4.csv",C,"professional services contract report","FY2017 Q4","a31d98e255825248",".csv",
   "162042301, 3/1/2017-2/28/2018, $124,196. Also a Cyclomedia training order (street level).","yes"),
 s(G+"FY-2018-Q2.csv",C,"professional services contract report","FY2018 Q2","298a4026dbced0cb",".csv",
   "162042301, $124,196, total payments 41,522.","yes"),
 s(G+"FY-2018-Q4.csv",C,"professional services contract report","FY2018 Q4","31ac31c1cfbbab05",".csv",
   "162042302, 3/1/2018-2/28/2019, $499,928.52.","yes"),
 s(G+"FY-2019-Q3.csv",C,"professional services contract report","FY2019 Q3","d86f26f3965d50d5",".csv",
   "162042302 ($499,928.52) and 162042303 (3/1/2019-2/29/2020, $124,196).","yes"),
 s(G+"FY-2019-Q4.csv",C,"professional services contract report","FY2019 Q4","861232a5ee189f64",".csv",
   "162042303, $124,196, total payments 10,100.","yes"),
 s(G+"FY-2020-Q3.csv",C,"professional services contract report","FY2020 Q3","ed8bc9e9e529e1b0",".csv",
   "162042303 total payments 124,196; 2020422 (12/31/2019-12/30/2020) $140,000.","yes"),
 s(G+"FY-2020-Q4.csv",C,"professional services contract report","FY2020 Q4 (latest offered on phila.gov page)","3db5a13cdf0b91a2",".csv",
   "2020422, Pictometry, $140,000, total payments 0.","yes"),
 s("https://www.phila.gov/contracts/data/professional-services/",C,"web page","Professional services contract data","e5fb607cce723269",".html","Links the CSV (FY 2020 Q4).","yes"),
 s("https://phlcouncil.com/wp-content/uploads/2026/03/OIT-Proposed-Budget-Detail.pdf","Philadelphia City Council","budget detail","OIT FY2027 proposed budget detail","df27e074c4c87b46",".pdf",
   "Pictometry lines: p19 General $25,000 (FY25 actual, FY26, FY27); p87 Water $300,000 FY25 actual, $436,000 FY26, $136,000 FY27 proposed; p99 Aviation $30,000 a year. p4 and p25 PGW contribution (p25 names Pictometry, 7/1/19-7/1/27). Budget lines, not a payment list.","yes"),
 s("https://phlcouncil.com/wp-content/uploads/2025/03/FY26-Budget-Hearings-Budget-Detail_OIT.pdf","Philadelphia City Council","budget detail","OIT FY2026 budget detail","c69f77f9ed1cee1e",".pdf",
   "Pictometry FY24 actual / FY25 original / FY25 estimate / FY26 proposed: p19 General 37,290/25,000/25,000/25,000; p87 Water 64,000/136,000/136,000/436,000; p98 Aviation 30,000 each. p25 PGW grant.","yes"),
 s("https://www.phila.gov/media/20230927120650/RFI-PWD-planimetric-data-20230915-q-and-a.pdf",C,"RFI question responses","2024 Planimetrics RFI Q&A","4f648463d02ef6e7",".pdf",
   "p3 Q12: current contract EagleView (Pictometry); imagery RFP closed 9/12/23.","yes"),
 s("https://www.phila.gov/media/20230915142744/RFI-PWD-planimetric-data-20230915.pdf",C,"RFI","Planimetric data RFI","272ba93fe4118264",".pdf",
   "Planimetric capture for Water Department, 3-inch ortho. No price.","partial"),
 s(E+"Reports.aspx",C+" (eContract Philly)","report index","Contract reports","a77db781aaec14c6",".aspx",
   "Lists quarterly, FY23 retrospective and FY25 prospective reports. The document windows returned an empty frame to the tool.","partial"),
 s("https://www.dvrpc.org/Aerials","DVRPC","web page","Aerial imagery","977f7387b37f8033",".html","DVRPC's own 5-year orthoimagery; nothing on a 2017 Pictometry flight.","no"),
 s("https://maps.pasda.psu.edu/arcgis/rest/services/pasda/CityPhilly/MapServer?f=pjson","PASDA","map service description","CityPhilly layers","c032ddb8dc8a1ad5",".html","No 2017 imagery or Pictometry mention.","no"),
]
open(R+"/sources.jsonl","w").write("".join(json.dumps(r)+"\n" for r in rows))
