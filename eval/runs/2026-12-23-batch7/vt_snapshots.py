"""Split the saved Vermont payment rows into one dated snapshot per purchase and company."""
import json
D = "2026-12-23"
rows = json.load(open("eval/runs/2026-12-23-batch7/vt-ledger/raw/25b5c51598d242cf.json"))
keep = lambda r: r["govtunit"] in ("Agency of Digital Services", "Commerce & Communty Dev Agency") and float(r["amt"]) > 0
ortho = lambda r: any(w in r["description"] for w in ("Orthophoto", "Quadrangle"))
sets = {
    "orthophotos-quantum-spatial": lambda r: r["vno"] == "0000351791" and ortho(r),
    "orthophotos-aerial-services": lambda r: r["vno"] == "0000306677" and ortho(r),
    "orthophotos-sanborn": lambda r: r["vno"] == "0000390122" and ortho(r) and r["vendor"] != "AppGeo",
    "orthophotos-appgeo": lambda r: r["vno"] == "0000390122" and ortho(r) and r["vendor"] == "AppGeo",
    "vcgi-sanborn": lambda r: r["vno"] == "0000390122" and r["description"] == "ADS VCGI",
    "lidar-sanborn": lambda r: r["vno"] == "0000390122" and "LIDAR" in r["description"],
    "orthophotos-greenman-pedersen": lambda r: r["vno"] == "0000009158" and ortho(r),
}
for name, f in sets.items():
    s = [r for r in rows if keep(r) and f(r)]
    ids = {(r["qtrending"], r["amt"]) for r in s}
    assert len(ids) == len(s), name
    json.dump(s, open(f"data/snapshots/vt-payments-{name}-{D}.json", "w"), indent=1)
    print(name, len(s), round(sum(float(r["amt"]) for r in s), 2), s[0]["qtrending"][:10], s[-1]["qtrending"][:10])
