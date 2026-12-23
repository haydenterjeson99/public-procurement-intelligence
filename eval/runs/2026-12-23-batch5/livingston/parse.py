import re,sys,html
h=open(sys.argv[1],errors='ignore').read()
seen=set()
for u,t in re.findall(r'<a[^>]+href="([^"]+)"[^>]*>(.*?)</a>',h,re.S):
    t=html.unescape(re.sub(r'<[^>]+>|\s+',' ',t)).strip()
    if re.search(r'ViewFile|Archive|DocumentCenter',u) and (u,t) not in seen:
        seen.add((u,t)); print(u,'|',t[:100])
