import re,sys,html
for f in sys.argv[1:]:
    s=open(f,errors='ignore').read()
    print('=====',f)
    body=re.sub(r'(?s)<(script|style).*?</\1>','',s)
    for u,t in re.findall(r'(?s)<a [^>]*href="([^"]+)"[^>]*>(.*?)</a>',body):
        if re.search(r'pdf|doc|upload|minute|agenda|budget|audit|upwp|drive|archive|financ|rfp',u+t,re.I):
            print(u,'|',re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>','',t))).strip()[:80])
    t=html.unescape(re.sub(r'\s+',' ',re.sub('<[^>]+>',' ',body)))
    for m in re.finditer(r'(?i)aerial|imagery|lidar|orthophot|planimetric|flyover|eagleview|pictometry',t):
        print('  KW:',t[max(0,m.start()-150):m.start()+200])
