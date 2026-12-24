#!/usr/bin/env python3
"""Streets of Manhattanville, Tiemann Place to 129th Street between Riverside Drive and Amsterdam Avenue -> assets/world/north_ground.bin.
The detailed ground of cook_world.py ends at y = 640; this carries roads, kerbs, pavements and yards on to y = 980, coarser and draped on the same terrain.bin.
  cook_north.py RAWDIR [WORLDDIR]      (RAWDIR: what fetch_geodata.py wrote). Read by northGround() in src/area_north.cpp."""
import sys, os, json, math, struct
import numpy as np, shapely
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from frame import ll2loc
import earcut
RAW = sys.argv[1]; OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "..", "assets", "world")
AREA = unary_union([box(-300, 640, 180, 700), box(-340, 700, 180, 980)])      # the same rectangles stand in northBox() of src/area_north.cpp
def load(n): return json.load(open(f"{RAW}/{n}.geojson"))["features"]
def toloc(g):
    P = [] if not g else [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"] if g["type"] == "MultiPolygon" else []
    out = []
    for p in P:
        r = [[ll2loc(*c[:2]) for c in ring] for ring in p]; q = Polygon(r[0], r[1:]).buffer(0)
        if q.intersects(AREA): out += [a for a in getattr(q, "geoms", [q]) if a.area > .05]
    return out
def polys(g): return [] if g.is_empty else [g] if g.geom_type == "Polygon" else [p for q in getattr(g, "geoms", []) for p in polys(q)]
d = open(f"{OUT}/terrain.bin", "rb").read() if os.path.exists(f"{OUT}/terrain.bin") else None
if d is None: sys.exit("terrain.bin is not there")
p = 0; G = []
for _ in range(2):
    x0, y0, st, w, h = struct.unpack_from("<fffii", d, p); p += 20; G.append((x0, y0, st, w, h, np.frombuffer(d, "<f4", w * h, p).reshape(h, w))); p += 4 * w * h
def at(g, x, y):
    x0, y0, st, w, h, Z = g; u, v = min(max((x - x0) / st, 0), w - 1.001), min(max((y - y0) / st, 0), h - 1.001); i, j = int(u), int(v); a, b = u - i, v - j
    return float((Z[j, i] * (1 - a) + Z[j, i + 1] * a) * (1 - b) + (Z[j + 1, i] * (1 - a) + Z[j + 1, i + 1] * a) * b)
def H(x, y): k = min(1, max(0, (y - 655) / 40)); return at(G[0], x, min(y, 695)) * (1 - k) + at(G[1], x, y) * k      # from the fine grid over to the coarse one
road = unary_union([q for f in load("roadbed") for q in toloc(f["geometry"])]).intersection(AREA).buffer(0)
curb = road.buffer(.18, join_style=2).difference(road).intersection(AREA)
walk = unary_union([q for f in load("sidewalk") for q in toloc(f["geometry"])]).intersection(AREA).difference(unary_union([road, curb])).buffer(0)
foot = unary_union([q.buffer(-.3) for n in ("buildings_near", "buildings_far") for f in load(n) for q in toloc(f["geometry"])])
yard = AREA.difference(unary_union([road, curb, walk, foot]))
osm = json.load(open(f"{RAW}/osm.json"))["elements"]
ways = [(e, [ll2loc(q["lon"], q["lat"]) for q in e["geometry"]]) for e in osm if e["type"] == "way" and e.get("geometry") and e.get("tags", {}).get("footway") == "crossing"]
ramps = np.array([ll2loc(e["lon"], e["lat"]) for e in osm if e["type"] == "node" and e.get("tags", {}).get("barrier") == "kerb"] + [q for e, L in ways for q in (L[0], L[-1])] or [(1e6, 1e6)])
def kerbh(x, y): return .15 * min(1, max(.1, (np.min(np.hypot(ramps[:, 0] - x, ramps[:, 1] - y)) - 1.0) / 1.4))
def drape(g, up, cell):
    out = []
    for q in polys(shapely.set_precision(g, .005)):
        shapely.prepare(q); x0, y0, x1, y1 = q.bounds
        for i in range(math.floor(x0 / cell), math.ceil(x1 / cell)):
            col = q.intersection(box(i * cell, y0 - 1, (i + 1) * cell, y1 + 1))
            if col.is_empty: continue
            for j in range(math.floor(y0 / cell), math.ceil(y1 / cell)):
                for r in polys(col.intersection(box(i * cell, j * cell, (i + 1) * cell, (j + 1) * cell))):
                    if r.area < 1e-2: continue
                    V, T = earcut.triangulate(r); Z = [H(x, y) + (kerbh(x, y) if up else 0) for x, y in V]
                    for a, b, c in T: out.append((*V[a], Z[a], *V[b], Z[b], *V[c], Z[c]))
    return out
L = {"road": drape(road, 0, 10), "curb": drape(curb, 1, 10), "sidewalk": drape(walk, 1, 10), "yard": drape(yard, 1, 20)}
F = []; near = curb.buffer(.03); shapely.prepare(near)
for q in polys(road.buffer(.002).buffer(-.002)):
    for r in [q.exterior, *q.interiors]:
        c = np.array(r.coords)
        for a, b in zip(c, c[1:]):
            m = (a + b) / 2
            if not shapely.contains_xy(near, *m): continue
            n = max(1, int(np.hypot(*(b - a)) / 5)); s = [a + (b - a) * k / n for k in range(n + 1)]
            for u, v in zip(s, s[1:]): F.append((*u, H(*u), H(*u) + kerbh(*u), *v, H(*v), H(*v) + kerbh(*v)))
c = np.array(shapely.geometry.polygon.orient(AREA).exterior.coords)      # a skirt round the rim, over the step to the coarse land outside
for a, b in zip(c, c[1:]):
    n = max(1, int(np.hypot(*(b - a)) / 10)); s = [a + (b - a) * k / n for k in range(n + 1)]
    if abs(a[1] - 640) < .1 and abs(b[1] - 640) < .1: continue
    for u, v in zip(s, s[1:]): F.append((*u, H(*u) - 1.5, H(*u), *v, H(*v) - 1.5, H(*v)))
with open(f"{OUT}/north_ground.bin", "wb") as f:
    f.write(struct.pack("<i", len(L)))
    for k, t in L.items(): f.write(struct.pack("<B", len(k)) + k.encode()); a = np.array(t, "<f4").reshape(-1, 9); f.write(struct.pack("<i", len(a)) + a.tobytes()); print(k, len(a), end="  ")
    a = np.array(F, "<f4"); f.write(struct.pack("<i", len(a)) + a.tobytes()); print("kerb faces", len(a))
