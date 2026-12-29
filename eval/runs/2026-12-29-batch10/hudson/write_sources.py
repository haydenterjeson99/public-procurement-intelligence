import json
R='eval/runs/2026-12-29-batch10/hudson'
log=[json.loads(l) for l in open(R+'/searches.jsonl')]
info={
 'cdd916d000dda55f':('agenda','Board of Freeholders/Commissioners regular agenda, March 25, 2021','PDF p.3, item 12 (state contracts): SHI International, Near Map Imagery $22,660.00, Division of Digital Information. Agenda only, no vote recorded.','yes'),
 '04fa17a2843981ba':('agenda','Final regular agenda, April 13, 2022','PDF p.2, item 15 (state contracts): Dell Marketing, Near Map Imagery Annual Maintenance $23,970.00 (line total $53,970.00). Agenda only.','yes'),
 '7b4894b883e11475':('agenda','Regular agenda, April 13, 2023','PDF p.5, item 18 (state contracts): Dell Marketing, Annual Maintenance Contract for Nearmap Imagery $25,168.00. Agenda only.','yes'),
 '6487240710d62115':('agenda','Final regular agenda, April 11, 2024','PDF p.2, item 7 (state contracts): Dell Marketing, Near Map Imagery Software Contract $27,551.02. Agenda only.','yes'),
 'feac0bace4fdf0f4':('agenda','Regular agenda, April 9, 2026','PDF p.2, item 9 (state contracts): Dell Marketing, Annual Renewal Nearmap Subscription $31,525.42.','yes'),
 '1015ccb7c3243662':('minutes (court reporter transcript)','Regular meeting transcript, April 9, 2026','PDF pp.32-33: roll-call vote approving the consent items (items 13 amended, 20 moved). Does not name Nearmap. 108 pages scanned; pp.1-60 OCR read.','yes'),
}
with open(R+'/sources.jsonl','w') as out:
    for d in log:
        if d.get('tool')!='fetch' or not d.get('saved'): continue
        k=d['sha256_16']
        if k in info: st,title,what,useful=info[k]
        else:
            st='web page' if d['saved'].endswith('.html') else 'agenda'
            title=d['url'].rsplit('/',2)[-2 if d['url'].endswith('/') else -1]
            what='Index of meeting documents' if st=='web page' else 'No Nearmap, EagleView, Pictometry or aerial imagery line found in text'
            useful='partial' if st=='web page' else 'no'
        out.write(json.dumps({'url':d['url'],'publisher':'Hudson County, NJ','source_type':st,'title':title,'date_found':'2026-12-29','robots_txt':d['robots'],'saved':d['saved'],'text':d.get('text') or (d['saved']+'.txt' if k=='1015ccb7c3243662' else None),'scan':bool(d.get('scan')),'what_it_seems_to_contain':what,'useful':useful})+'\n')
