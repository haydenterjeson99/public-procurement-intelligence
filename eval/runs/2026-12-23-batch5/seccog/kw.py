import re,sys
for f in sys.argv[1:]:
    s=open(f,errors='ignore').read()
    parts=re.split(r'\f|(?====== \[OCR page)',s)
    print('=== ',f,len(parts),'parts |',' '.join(s[:200].split()))
    for i,t in enumerate(parts,1):
        m0=re.search(r'OCR page (\d+)',t[:40]); n=m0.group(1) if m0 else i
        for m in re.finditer(r'(?i)aerial|imagery|lidar|li-dar|orthophot|planimetric|fly-?over|\bflight\b|\bfly\b|\bflown|\bortho|pictometry|eagleview',t):
            print(' p%s:'%n,' '.join(t[max(0,m.start()-200):m.start()+250].split()))
