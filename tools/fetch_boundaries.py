"""Download NYS civil boundaries (counties, cities and towns, villages) as simplified GeoJSON.

Source: NYS GIS Clearinghouse, Civil Boundaries Program (https://gis.ny.gov/civil-boundaries),
served by the NYS_Civil_Boundaries FeatureServer. No robots.txt on nysgeohub.ny.gov (404 on 2026-12-06).
The server simplifies shapes (maxAllowableOffset) so the files stay small enough for a browser map.

Run: .venv/bin/python tools/fetch_boundaries.py
Writes data/boundaries/{counties,cities_towns,villages}.geojson and data/boundaries/meta.json.
"""
import datetime as dt, json, os, re, time, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SERVICE = "https://nysgeohub.ny.gov/arcgis/rest/services/Boundaries/NYS_Civil_Boundaries/FeatureServer"
UA = "ppi-research/0.1 (Claude Code)"
OFFSET = 0.0004  # degrees, roughly 35 to 45 m in New York
LAYERS = {
    "counties": (3, "NAME,ABBREV,FIPS_CODE,SWIS,NYC,CALC_SQ_MI,DATEMOD"),  # Counties Shoreline: clipped to major water, for display
    "cities_towns": (6, "NAME,MUNI_TYPE,COUNTY,FIPS_CODE,SWIS,CALC_SQ_MI,DATEMOD"),
    "villages": (7, "NAME,TOWN,COUNTY,FIPS_CODE,SWIS,CALC_SQ_MI,DATEMOD"),
}


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.load(r)


def rounded(coords):
    if isinstance(coords[0], (int, float)):
        return [round(coords[0], 5), round(coords[1], 5)]
    return [rounded(c) for c in coords]


def main():
    out = os.path.join(ROOT, "data", "boundaries")
    os.makedirs(out, exist_ok=True)
    service = get(SERVICE + "?f=json")
    pub = re.search(r"Publication Date:\s*([A-Za-z]+ \d{4})", service.get("serviceDescription", ""))
    meta = {"service": SERVICE, "clearinghouse": "https://gis.ny.gov/civil-boundaries",
            "publication_date": pub.group(1) if pub else None,
            "retrieved_on": dt.date.today().isoformat(), "max_allowable_offset_degrees": OFFSET,
            "use_limitation": "Planning and general use only; not a substitute for legal boundary information kept by the NYS Department of State.",
            "layers": {}}
    for name, (layer, fields) in LAYERS.items():
        q = urllib.parse.urlencode({"where": "1=1", "outFields": fields, "outSR": 4326, "f": "geojson",
                                    "maxAllowableOffset": OFFSET, "geometryPrecision": 5,
                                    "orderByFields": "OBJECTID", "resultRecordCount": 2000})
        gj = get(f"{SERVICE}/{layer}/query?{q}")
        if gj.get("properties", {}).get("exceededTransferLimit"):
            raise SystemExit(f"{name}: more than 2000 features, add paging")
        for f in gj["features"]:
            f["geometry"]["coordinates"] = rounded(f["geometry"]["coordinates"])
            f.pop("id", None)
        gj = {"type": "FeatureCollection", "features": gj["features"]}
        with open(os.path.join(out, name + ".geojson"), "w") as fh:
            json.dump(gj, fh, separators=(",", ":"), sort_keys=True)
        meta["layers"][name] = {"layer_id": layer, "features": len(gj["features"])}
        print(name, len(gj["features"]))
        time.sleep(2)
    with open(os.path.join(out, "meta.json"), "w") as fh:
        json.dump(meta, fh, indent=1)


if __name__ == "__main__":
    main()
