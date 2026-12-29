import csv,glob,os,sys
s={}
for f in glob.glob(sys.argv[1]+"/*.csv"):
    for r in csv.reader(open(f,encoding="latin-1")):
        j=" ".join(r).lower()
        if any(k in j for k in ["pictometry","eagle view","eagleview","nearmap","planimetric","lidar","photogram","orthograph","sanborn","nv5","vexcel","aerial"]):
            s[tuple(r[:12])]=os.path.basename(f)
for r,f in sorted(s.items()): print(f,r)
