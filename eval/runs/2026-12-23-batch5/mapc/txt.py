import re,sys,html
for f in sys.argv[1:]:
    s=open(f,errors='ignore').read()
    s=re.sub(r'(?s)<(script|style|nav|header|footer).*?</\1>','',s)
    s=html.unescape(re.sub(r'<[^>]+>',' ',s))
    s=re.sub(r'\s+',' ',s)
    print("==",f,len(s))
    last=0
    for m in re.finditer(r'(?i)ortho|planimetr|aerial|flyover|imagery|oblique',s):
        if m.start()>last:
            print("  ..",s[max(0,m.start()-200):m.end()+300]); last=m.end()+300
