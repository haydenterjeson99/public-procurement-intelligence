"""Download places for the states outside New York from the Census Bureau, as simplified GeoJSON.

Source: TIGERweb, the "Generalized" cartographic boundary service (public domain). Shapes are
clipped to the shoreline. New York keeps its own state boundary files (tools/fetch_boundaries.py),
which also hold villages inside towns.

Run: .venv/bin/python tools/fetch_census_boundaries.py region     # outlines of the nine states
     .venv/bin/python tools/fetch_census_boundaries.py ct         # one state in pipeline/states.yaml
Writes data/boundaries/region.geojson and data/boundaries/<state>/{counties,subdivisions,places}.geojson
with a meta.json beside them.
"""
import datetime as dt, json, os, sys, urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import fetch  # noqa: E402
import yaml  # noqa: E402
from fetch_boundaries import rounded  # noqa: E402

VINTAGE = "ACS2025"
BASE = f"https://tigerweb.geo.census.gov/arcgis/rest/services/Generalized_{VINTAGE}"
RUN = "eval/runs/2026-12-22-boundaries"
LAYERS = {"counties": ("State_County", "Counties 500K"), "subdivisions": ("Places_CouSub_ConCity_SubMCD", "County Subdivisions 500K"),
          "places": ("Places_CouSub_ConCity_SubMCD", "Incorporated Places 500K")}


def get(url, note):
    path = fetch.get(url, os.path.join(ROOT, RUN), note)
    if not path:
        raise SystemExit(f"not fetched: {url}")
    with open(os.path.join(ROOT, path)) as f:
        return json.load(f)


def layer_id(service, name):
    """The layer that holds shapes. Names repeat: the first of a pair is for labels and returns no geometry."""
    layers = get(f"{BASE}/{service}/MapServer?f=json", f"{service} layers")["layers"]
    hits = [l["id"] for l in layers if l["name"] == name and not l.get("subLayerIds")]
    if not hits:
        raise SystemExit(f"{service}: no layer called {name}")
    return hits[-1]


def query(service, name, where, offset):
    lid = layer_id(service, name)
    q = urllib.parse.urlencode({"where": where, "outFields": "*", "outSR": 4326, "f": "geojson", "maxAllowableOffset": offset,
                                "geometryPrecision": 5, "returnGeometry": "true"})
    gj = get(f"{BASE}/{service}/MapServer/{lid}/query?{q}", f"{name}: {where}")
    if "features" not in gj:
        raise SystemExit(f"{name}: {json.dumps(gj)[:300]}")
    if gj.get("exceededTransferLimit") or (gj.get("properties") or {}).get("exceededTransferLimit"):
        raise SystemExit(f"{name}: server cut the list short, add paging")
    return gj["features"], lid


def save(path, feats, keep):
    out = []
    for f in sorted(feats, key=lambda f: f["properties"]["GEOID"]):
        if not f["geometry"]:
            raise SystemExit(f"no shape for {f['properties']}")
        f["geometry"]["coordinates"] = rounded(f["geometry"]["coordinates"])
        out.append({"type": "Feature", "properties": {k: f["properties"].get(k) for k in keep}, "geometry": f["geometry"]})
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as fh:
        json.dump({"type": "FeatureCollection", "features": out}, fh, separators=(",", ":"), sort_keys=True)
    print(os.path.relpath(path, ROOT), len(out), "shapes", os.path.getsize(path) // 1024, "KB")


def main():
    what = sys.argv[1]
    with open(os.path.join(ROOT, "pipeline", "states.yaml")) as f:
        cfg = yaml.safe_load(f)
    bdir = os.path.join(ROOT, "data", "boundaries")
    if what == "region":
        fips = [s["fips"] for s in cfg["region"].values()]
        feats, lid = query("State_County", "States 5M", "STATE IN (" + ",".join(f"'{x}'" for x in fips) + ")", 0.004)
        if len(feats) != len(fips):
            raise SystemExit(f"region: {len(feats)} shapes for {len(fips)} states")
        save(os.path.join(bdir, "region.geojson"), feats, ["GEOID", "NAME", "BASENAME"])
        return
    fips, meta = cfg["region"][what]["fips"], {
        "service": BASE, "publisher": "US Census Bureau, generalized cartographic boundaries", "url": "https://tigerweb.geo.census.gov/",
        "publication_date": VINTAGE.replace("ACS", "ACS "), "retrieved_on": dt.date.today().isoformat(), "max_allowable_offset_degrees": 0.0004,
        "use_limitation": "Generalized for display; not a legal boundary.", "layers": {}}
    for name, (service, layer) in LAYERS.items():
        feats, lid = query(service, layer, f"STATE='{fips}'", 0.0004)
        save(os.path.join(bdir, what, name + ".geojson"), feats, ["GEOID", "NAME", "BASENAME", "LSADC", "COUNTY", "FUNCSTAT", "AREALAND"])
        meta["layers"][name] = {"layer_id": lid, "features": len(feats)}
    with open(os.path.join(bdir, what, "meta.json"), "w") as fh:
        json.dump(meta, fh, indent=1)


if __name__ == "__main__":
    main()
