import sys, re
sys.path.insert(0,'tools'); import ocr
from concurrent.futures import ThreadPoolExecutor
pdf, pages = sys.argv[1], [int(x) for x in sys.argv[2].split(',')]
with ThreadPoolExecutor(3) as ex: t=list(ex.map(lambda n: ocr.read_page(pdf,n), pages))
with open(pdf+'.sel.txt','a') as f:
    for n,x in zip(pages,t):
        f.write(f"\n===== [OCR page {n}] =====\n{x}")
        d=re.search(r'(January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2},?\s*20\d\d',x)
        h=re.findall(r'(?im)^.*(pictom|eagle ?view|flyover|assess).*$',x)
        print(n, d.group(0) if d else '-', [l.strip() for l in re.findall(r'(?im)^.*(?:pictom|eagle ?view|flyover|assessment).*$',x)][:6])
