import re,sys,html,urllib.parse
h=open(sys.argv[1],errors='ignore').read()
h=re.sub(r'(?s)<(script|style|nav|header|footer)\b.*?</\1>','',h)
h=re.sub(r'(?s)<a[^>]+href="([^"]+)"[^>]*>(.*?)</a>',lambda m:m[2]+' ['+m[1]+']',h)
t=html.unescape(re.sub(r'<[^>]+>',' ',h))
print(re.sub(r'\s*\n\s*','\n',re.sub(r'[ \t]+',' ',t))[:int(sys.argv[2])])
