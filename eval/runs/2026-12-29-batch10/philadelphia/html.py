import re,sys
t=open(sys.argv[1],encoding="latin-1").read()
print(sorted(set(re.findall(r'href="[^"]*"',t)))[:80])
b=re.sub(r'<(script|style).*?</\1>','',t,flags=re.S)
b=re.sub(r'</tr>','\n',b,flags=re.I)
b=re.sub(r'<[^>]+>',' ',b)
print("\n".join(re.sub(r'\s+',' ',l) for l in b.split("\n") if not sys.argv[2:] or re.search(sys.argv[2],l,re.I))[:3000])
