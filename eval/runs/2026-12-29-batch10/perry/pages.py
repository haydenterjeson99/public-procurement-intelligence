import sys,re,glob,json,pypdf
for f in sys.argv[1:]:
    r=pypdf.PdfReader(f); print('==',f,len(r.pages))
    for i,pg in enumerate(r.pages,1):
        t=pg.extract_text() or ''
        hit=[l for l in t.split('\n') if re.search(r'(?i)pictometry|aerial|cap purch: reassess|GIS SERVICES|GIS MATCH|PROPOSED|APPROVED|ACTUAL|imagery|3106\.\d+.*total|flight',l)]
        if re.search(r'(?i)pictometry|aerial|reassess.*cap|cap purch: reassess|GIS SERVICES',t):
            print('--p',i); print('\n'.join(hit[:25])); print('HEAD:',t[:400].replace('\n',' | '))
