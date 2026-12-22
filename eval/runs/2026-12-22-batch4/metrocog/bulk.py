import sys,re,glob,json,os,collections
sys.path.insert(0,'tools'); import fetch,contextlib,io
R='eval/runs/2026-12-22-batch4/metrocog'
h=open(glob.glob(R+'/raw/bb7b*')[0]).read()
u=sorted(set(x for x in re.findall(r'href="([^"]+)"',h) if '/meetings/' in x or 's3.' in x))
print('all',len(u))
sel=[x for x in u if not x.endswith(('.m4a','.mp4','.mp3')) and re.search(r'/meetings/[^/]+/[^/]+',x) and re.search(r'minutes',x,re.I) and re.search(r'board|council|gtac|special',x,re.I)]
years=collections.Counter(re.findall(r'(20\d\d)',' '.join(sel)));print(len(sel),years)
json.dump(sel,open(R+'/minutes_urls.json','w'))
if len(sys.argv)>1:
    for x in sel:
        with contextlib.redirect_stdout(io.StringIO()) as o: p=fetch.get(x,R,'board/GTAC minutes, search for imagery')
        print(x.split('/meetings/')[1][:80], os.path.basename(p or 'FAIL'))
