"""Vermont vendor payments, purchase orders and contracts that name an imagery company or an imagery purpose."""
import subprocess, urllib.parse
D = "https://data.vermont.gov/resource/"
def like(col, words): return " OR ".join(f"upper({col}) like '%{w}%'" for w in words)
V = ["SANBORN", "NEARMAP", "PICTOMETRY", "EAGLEVIEW", "EAGLE VIEW", "QUANTUM SPATIAL", "NV5", "KUCERA", "AXIS GEO", "KEYSTONE AERIAL", "VEXCEL", "FUGRO", "PHOTO SCIENCE", "DEWBERRY", "WOOLPERT"]
P = ["ORTHOPHOTO", "ORTHO", "AERIAL PHOTO", "AERIAL IMAG", "LIDAR", "IMAGERY"]
S = {"$select": "qtrending,govtunit,vendor,description,account,amt", "$order": "qtrending", "$limit": 1000}
if __name__ == "__main__":
  for ds, q, note in [("p5kg-p2h8", dict(S, **{"$where": like("vendor", V)}), "payments by company"), ("p5kg-p2h8", dict(S, **{"$where": like("description", P)}), "payments by purpose"),
                    ("8ewu-igdm", {"$q": "sanborn", "$limit": 100}, "purchase orders"), ("dz5q-8uqb", {"$q": "sanborn", "$limit": 100}, "contracts")]:
      subprocess.run([".venv/bin/python", "tools/fetch.py", "get", f"{D}{ds}.json?{urllib.parse.urlencode(q)}", "--run", "eval/runs/2026-12-23-batch7/vt-ledger", "--note", note])
