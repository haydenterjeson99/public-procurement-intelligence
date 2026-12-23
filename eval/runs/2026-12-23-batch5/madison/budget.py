import subprocess,re,sys
for f in sys.argv[1:]:
    t=subprocess.run(['pdftotext','-layout',f,'-'],capture_output=True,text=True).stdout.split('\f')
    print('=====',f,len(t)-1,'pages','(scan)' if not ''.join(t).strip() else '')
    for i,p in enumerate(t,1):
        L=p.split('\n')
        for l in L:
            if re.search(r'(?i)pictomet|eagleview|aerial|orthop',l):
                print('p',i); print('\n'.join(x for x in L[:25] if re.search(r'(?i)actual|budget|adopted|amended|20\d\d',x))[:600]); print(l)
