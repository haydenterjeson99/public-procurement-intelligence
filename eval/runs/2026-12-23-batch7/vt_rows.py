import json, subprocess, urllib.parse
W = "vendor in ('Quantum Spatial Inc.','NV5 Geospatial','Aerial Services Inc','The Sanborn Map Company Inc','The Sanborn Map Company, Inc.','AppGeo','Greenman-Pedersen Inc') AND qtrending >= '2016-01-01'"
subprocess.run([".venv/bin/python", "tools/fetch.py", "get", "https://data.vermont.gov/resource/p5kg-p2h8.json?" + urllib.parse.urlencode({"$where": W, "$order": "qtrending", "$limit": 1000}), "--run", "eval/runs/2026-12-23-batch7/vt-ledger", "--note", "full rows, imagery companies"])
