#!/usr/bin/env python3
"""Download the open geodata the world is built from.

Sources (all public): NYC Open Data (building footprints, planimetrics, tree
census, landmarks database), OpenStreetMap via Overpass, NYC 3-D Building Model.
Usage: fetch_geodata.py OUTDIR
"""
import concurrent.futures as cf, json, os, sys, time, zlib, struct, requests

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
S = requests.Session()
S.headers["User-Agent"] = "campus-map-builder/1.0"
SOC = "https://data.cityofnewyork.us/resource/"
# detail area (Morningside Heights) and wide skyline area: S, W, N, E
NEAR = (40.7995, -73.9745, 40.8175, -73.9525)
FAR = (40.7800, -73.9950, 40.8420, -73.9250)

def socrata(name, ds, box, geom="the_geom", select=None):
    path = f"{OUT}/{name}.geojson"
    if os.path.exists(path): return name, "cached"
    feats, off = [], 0
    s, w, n, e = box
    while True:
        p = {"$where": f"within_box({geom},{n},{w},{s},{e})" if geom != "latlon" else
             f"latitude>{s} and latitude<{n} and longitude>{w} and longitude<{e}",
             "$limit": 10000, "$offset": off, "$order": ":id"}
        if select: p["$select"] = select
        for k in range(4):
            r = S.get(f"{SOC}{ds}.geojson", params=p, timeout=90)
            if r.ok: break
            time.sleep(2 ** k)
        if not r.ok: return name, f"HTTP {r.status_code} {r.text[:200]}"
        f = r.json()["features"]
        feats += f
        off += len(f)
        if len(f) < 10000: break
    json.dump({"type": "FeatureCollection", "features": feats}, open(path, "w"))
    return name, len(feats)

def overpass():
    path = f"{OUT}/osm.json"
    if os.path.exists(path): return "osm", "cached"
    s, w, n, e = NEAR
    q = f"[out:json][timeout:120];(nwr({s},{w},{n},{e}););out body geom;"
    for host in ("https://overpass-api.de", "https://overpass.kumi.systems", "https://overpass.private.coffee"):
        try:
            r = S.post(host + "/api/interpreter", data={"data": q}, timeout=150)
            if r.ok and r.text.startswith("{"):
                open(path, "w").write(r.text)
                return "osm", len(r.json()["elements"])
        except requests.RequestException as ex: err = ex
    return "osm", "failed"

LAYERS = [
    ("buildings_near", "5zhs-2jue", NEAR), ("buildings_far", "5zhs-2jue", FAR),
    ("roadbed", "i36f-5ih7", NEAR), ("sidewalk", "52n9-sdep", NEAR),
    ("elevation", "9uxf-ng6q", FAR), ("retaining", "s2pi-ccum", NEAR),
    ("forestry_trees", "hn5i-inap", NEAR, "location"),
    ("landmarks", "gpmc-yuvp", NEAR), ("hydrants", "5bgh-vtsn", NEAR),
    ("openspace", "y6ja-fw4f", NEAR),
]
with cf.ThreadPoolExecutor(6) as ex:
    jobs = [ex.submit(socrata, *l) for l in LAYERS] + [ex.submit(overpass)]
    for j in cf.as_completed(jobs):
        try: print(*j.result(), flush=True)
        except Exception as e: print("ERR", e, flush=True)
