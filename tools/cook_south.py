#!/usr/bin/env python3
"""108th Street and the blocks up to 109th, from Riverside Drive's corner to the houses on Amsterdam Avenue -> assets/world/south_ground.bin.
The detailed ground of cook_world.py ends at y = -700; this carries roads, kerbs, pavements, yards, the mall in Broadway and the street trees on to the house fronts on the
south side of 108th Street, draped on terrain.bin (its near grid ends at the same line, y = -760).
  cook_south.py RAWDIR [WORLDDIR]      (RAWDIR: what fetch_geodata.py wrote). Read by southGround() in src/area_north.cpp."""
import sys, os, json, math, struct
import numpy as np, shapely
from shapely.geometry import Polygon, LineString, box
from shapely.ops import unary_union
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from frame import ll2loc
import earcut
RAW = sys.argv[1]; OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "..", "assets", "world")
AREA = box(-280, -760, 180, -700)      # the same rectangle stands in southBox() of src/area_north.cpp
def load(n): return json.load(open(f"{RAW}/{n}.geojson"))["features"]
def toloc(g):
    P = [] if not g else [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"] if g["type"] == "MultiPolygon" else []; out = []
    for p in P:
        r = [[ll2loc(*c[:2]) for c in ring] for ring in p]; q = Polygon(r[0], r[1:]).buffer(0)
        if q.intersects(AREA): out += [a for a in getattr(q, "geoms", [q]) if a.area > .05]
    return out
def polys(g): return [] if g.is_empty else [g] if g.geom_type == "Polygon" else [p for q in getattr(g, "geoms", []) for p in polys(q)]
d = open(f"{OUT}/terrain.bin", "rb").read(); x0, y0, st, w, h = struct.unpack_from("<fffii", d); Z = np.frombuffer(d, "<f4", w * h, 20).reshape(h, w)
def H(x, y):
    u, v = min(max((x - x0) / st, 0), w - 1.001), min(max((y - y0) / st, 0), h - 1.001); i, j = int(u), int(v); a, b = u - i, v - j
    return float((Z[j, i] * (1 - a) + Z[j, i + 1] * a) * (1 - b) + (Z[j + 1, i] * (1 - a) + Z[j + 1, i + 1] * a) * b)
road = unary_union([q for f in load("roadbed") for q in toloc(f["geometry"])]).intersection(AREA).buffer(.05).buffer(-.05)
mall = unary_union([q for f in load("openspace") if f["properties"].get("park_name") == "Broadway Malls" for q in toloc(f["geometry"])]).intersection(AREA); road = road.difference(mall.buffer(.18)).buffer(0)
curb = road.buffer(.18, join_style=2).difference(road).intersection(AREA)
walk = unary_union([q for f in load("sidewalk") for q in toloc(f["geometry"])]).intersection(AREA).difference(unary_union([road, curb, mall])).buffer(0)
nose = unary_union([mall.intersection(box(-150, -746, -120, -737)), mall.intersection(box(-150, -760, -120, -752))]); mall = mall.difference(nose).difference(curb).buffer(0); walk = unary_union([walk, nose]).difference(unary_union([road, curb])).buffer(0)      # the paved ends of the mall
def feet():
    d = open(f"{OUT}/buildings.bin", "rb").read(); n = struct.unpack_from("<i", d)[0]; p = 4; out = []
    for _ in range(n):
        cx, cy = struct.unpack_from("<ff", d, p + 20); p += 28
        for k in range(4): p += 1 + d[p]
        m = struct.unpack_from("<i", d, p)[0]; p += 4
        for _ in range(m):
            t, k = chr(d[p]), d[p + 1]; p += 2
            if t in "GR" and k > 2 and -830 < cy < -640: out.append(Polygon(np.frombuffer(d, "<i2", k * 3, p).reshape(-1, 3)[:, :2] / 100. + [cx, cy]).buffer(0))
            p += k * 6
    return unary_union(out).buffer(-.35)
yard = AREA.difference(unary_union([road, curb, walk, mall, feet()]))
osm = json.load(open(f"{RAW}/osm.json"))["elements"]
ways = [[ll2loc(q["lon"], q["lat"]) for q in e["geometry"]] for e in osm if e["type"] == "way" and e.get("geometry") and e.get("tags", {}).get("footway") == "crossing"]
ramps = np.array([ll2loc(e["lon"], e["lat"]) for e in osm if e["type"] == "node" and e.get("tags", {}).get("barrier") == "kerb"] + [q for L in ways for q in (L[0], L[-1])] or [(1e6, 1e6)])
def kerbh(x, y): return .15 * min(1, max(.1, (np.min(np.hypot(ramps[:, 0] - x, ramps[:, 1] - y)) - 1.0) / 1.4))
CELL = 4      # as in cook_world.py: neighbours share their corners
def drape(g, up):
    out = []
    for q in polys(shapely.set_precision(g, .005)):
        shapely.prepare(q); a0, b0, a1, b1 = q.bounds
        for i in range(math.floor(a0 / CELL), math.ceil(a1 / CELL)):
            col = q.intersection(box(i * CELL, b0 - 1, (i + 1) * CELL, b1 + 1))
            if col.is_empty: continue
            for j in range(math.floor(b0 / CELL), math.ceil(b1 / CELL)):
                for r in polys(col.intersection(box(i * CELL, j * CELL, (i + 1) * CELL, (j + 1) * CELL))):
                    if r.area < 1e-2: continue
                    V, T = earcut.triangulate(r); S = [H(x, y) + (kerbh(x, y) if up else 0) for x, y in V]
                    for a, b, c in T: out.append((*V[a], S[a], *V[b], S[b], *V[c], S[c]))
    return out
L = {"road": drape(road, 0), "curb": drape(curb, 1), "sidewalk": drape(walk, 1), "yard": drape(yard, 1), "parkgrass": drape(mall, 1)}
def cells(a, b):
    t = {0., 1.}
    for k in (0, 1):
        lo, hi = sorted((a[k], b[k]))
        if hi - lo > 1e-6: t |= {(m * CELL - a[k]) / (b[k] - a[k]) for m in range(math.ceil(lo / CELL), math.floor(hi / CELL) + 1)}
    return [a + (b - a) * q for q in sorted(q for q in t if 0 <= q <= 1)]
F = []; near = curb.buffer(.03); shapely.prepare(near)
for q in polys(road.buffer(.002).buffer(-.002)):
    for r in [q.exterior, *q.interiors]:
        c = np.array(r.coords)
        for a, b in zip(c, c[1:]):
            if not shapely.contains_xy(near, *((a + b) / 2)): continue
            s = cells(a, b)
            for u, v in zip(s, s[1:]): F.append((*u, H(*u), H(*u) + kerbh(*u), *v, H(*v), H(*v) + kerbh(*v)))
SP, TR = [], []      # street trees: the Parks inventory
for f in load("forestry_trees"):
    g, p = f["geometry"], f["properties"]
    if not g or p.get("tpstructure") not in (None, "Full") or p.get("tpcondition") == "Dead": continue
    x, y = ll2loc(*g["coordinates"][:2]); n = (p.get("genusspecies") or "").split(" - ")[-1].strip() or "Unknown"
    if not (-760 < y <= -700 and -280 < x < 180) or shapely.contains_xy(road, x, y) or any((x - t[0]) ** 2 + (y - t[1]) ** 2 < 1.2 for t in TR): continue
    if n not in SP: SP.append(n)
    TR.append((x, y, min(60, max(2., float(p.get("dbh") or 6))) * .0254, SP.index(n)))
s1 = lambda s: bytes([len(s.encode())]) + s.encode()
with open(f"{OUT}/south_ground.bin", "wb") as f:
    f.write(struct.pack("<i", len(L)))
    for k, T in L.items(): f.write(s1(k) + struct.pack("<i", len(T)) + np.array(T, "<f4").reshape(-1, 9).tobytes())
    f.write(struct.pack("<i", len(F)) + np.array(F, "<f4").reshape(-1, 8).tobytes())
    f.write(struct.pack("<i", len(SP)) + b"".join(s1(s) for s in SP) + struct.pack("<i", len(TR)) + np.array(TR, "<f4").reshape(-1, 4).tobytes())
print({k: len(v) for k, v in L.items()}, "kerb faces", len(F), "trees", len(TR), SP, [round(g.area) for g in (road, walk, yard, mall)])
