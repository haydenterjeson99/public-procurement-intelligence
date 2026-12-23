import re,glob,sys,subprocess,os
R=os.path.dirname(os.path.abspath(__file__))
pat=re.compile(r'(?i)pictometry|eagle ?view|orthoimag|orthophot|ortho |aerial (imag|photo)|oblique imag|planimetric|lidar')
for p in sorted(glob.glob(R+'/raw/*.pdf')):
    t=subprocess.run(['pdftotext','-layout',p,'-'],capture_output=True,text=True).stdout.split('\f')
    for i,pg in enumerate(t,1):
        h=[m for m in pat.finditer(pg)]
        if h:
            m=h[0]; print(os.path.basename(p)[:16],'p%d/%d'%(i,len(t)-1),len(h),re.sub(r'\s+',' ',pg[max(0,m.start()-150):m.end()+150]))
    if not any(x.strip() for x in t): print('NOTEXT',os.path.basename(p))
