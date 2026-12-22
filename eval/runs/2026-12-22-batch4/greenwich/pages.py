import re,glob,sys,subprocess
pat=r'GIS Map|GIS\)|aerial photo|areial|Pictometry|planim|flyover|fly-?over|Flyover'
for f in sorted(glob.glob(sys.argv[1]+'/raw/*.pdf')):
    pg=subprocess.run(['pdftotext','-layout',f,'-'],capture_output=True,text=True).stdout.split('\f')
    print(f.split('/')[-1],len(pg)-1,[i+1 for i,t in enumerate(pg) if re.search(pat,t,re.I)])
