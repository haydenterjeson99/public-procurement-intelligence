"""Vermont contracts and purchase orders for imagery companies or imagery purposes."""
import json, subprocess, urllib.parse
from vt_ledger import D, like
V = ["SANBORN MAP", "NEARMAP", "PICTOMETRY", "EAGLEVIEW", "QUANTUM SPATIAL", "NV5", "AERIAL SERVICES", "GREENMAN", "APPGEO", "APPLIED GEOGRAPHICS", "KUCERA", "VEXCEL"]
P = ["ORTHOPHOTO", "ORTHOIMAG", "AERIAL", "IMAGERY", "LIDAR", "VCGI"]
for ds, q, n in [("dz5q-8uqb", like("vendor_name", V) + " OR " + like("description", P), "contracts"),
              ("8ewu-igdm", like("vendor_name", V) + " OR " + like("item_long_descr", P), "purchase orders"),
              ("p5kg-p2h8", "(" + like("vendor", ["AERIAL SERVICES", "GREENMAN", "APPGEO", "APPLIED GEO"]) + ") AND qtrending >= '2016-01-01'", "payments to other firms")]:
    subprocess.run([".venv/bin/python", "tools/fetch.py", "get", f"{D}{ds}.json?{urllib.parse.urlencode({'$where': q, '$limit': 1000})}", "--run", "eval/runs/2026-12-23-batch7/vt-ledger", "--note", n])
