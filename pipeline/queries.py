"""Run the summary queries in queries/*.sql against the warehouse.

Run: .venv/bin/python pipeline/queries.py [name ...]
"""
import glob, os, sys

import duckdb

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def run_all(con, names=None):
    out = {}
    for path in sorted(glob.glob(os.path.join(ROOT, "queries", "*.sql"))):
        name = os.path.splitext(os.path.basename(path))[0]
        if names and name not in names:
            continue
        with open(path) as f:
            rel = con.sql(f.read())
        out[name] = {"columns": rel.columns, "rows": [list(r) for r in rel.fetchall()]}
    return out


if __name__ == "__main__":
    con = duckdb.connect(os.path.join(ROOT, "build", "warehouse.duckdb"), read_only=True)
    for name, res in run_all(con, sys.argv[1:]).items():
        print(f"\n== {name} ({len(res['rows'])} rows)")
        print(" | ".join(res["columns"]))
        for r in res["rows"]:
            print(" | ".join("" if v is None else str(v) for v in r))
